#!/usr/bin/env python3
"""Optional DeepSeek API Bridge for swarm.L.

Strictly scoped to the ONLY three approved optional swarm.L capabilities:
  1. verify-code  : Final swarm review of source code / diffs
  2. verify-image : Final swarm visual review of images / UI screenshots
  3. batch        : High-concurrency repetitive batch tasks

Also exposes read-only diagnostics:
  - status : Check whether DEEPSEEK_API_KEY is configured (NEVER prints the key)
  - models : List available model IDs + recommendation/deprecation hints

Safety guarantees:
  - Explicit `--model <id>` is REQUIRED for verify-code, verify-image, and batch
    so callers never silently invoke an unapproved model.
  - Known deprecated models (such as `deepseek-v4-pro`) are blocked by default
    unless `--allow-deprecated-model` is explicitly passed.
  - Text-only models are unconditionally rejected for `verify-image`.
  - Zero third-party dependencies (Python 3.9+ standard library only).
  - Never prints, logs, or persists API keys.
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_BASE_URL = "https://api.deepseek.com"
RECOMMENDED_MODEL = "deepseek-flash"
DEFAULT_REASONING_EFFORT = "max"
ALLOWED_REASONING_EFFORTS = ("max", "high", "low", "none")

TEXT_ONLY_MODELS = {"deepseek-v4-pro"}
DEPRECATED_MODELS = {
    "deepseek-v4-pro": "Legacy/deprecated text-only model; superseded by deepseek-flash.",
}
ALLOWED_IMAGE_MIMES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
MAX_INLINE_IMAGE_BYTES = 20 * 1024 * 1024  # 20 MiB per image safety cap


def _read_windows_registry_env(var_name: str) -> Tuple[Optional[str], Optional[str]]:
    """Read an environment variable from Windows User/Machine registry if present."""
    if sys.platform != "win32":
        return None, None
    try:
        import winreg  # type: ignore
    except ImportError:
        return None, None

    locations = [
        (winreg.HKEY_CURRENT_USER, r"Environment", "windows_user_env"),
        (
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
            "windows_machine_env",
        ),
    ]
    for root, subkey, label in locations:
        try:
            with winreg.OpenKey(root, subkey) as key:
                value, _ = winreg.QueryValueEx(key, var_name)
                if isinstance(value, str) and value.strip():
                    return value.strip(), label
        except OSError:
            continue
    return None, None


def _read_local_config() -> Dict[str, Any]:
    """Read optional untracked user-level local config outside any git repository."""
    cfg_path = Path.home() / ".gemini" / "config" / "swarm-l.local.json"
    if not cfg_path.is_file():
        return {}
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def resolve_setting(
    env_name: str, local_key: str, default: Optional[str] = None
) -> Tuple[Optional[str], Optional[str]]:
    """Resolve a setting from process env -> Windows registry env -> local user config -> default."""
    val = os.environ.get(env_name)
    if val and val.strip():
        return val.strip(), "process_env"

    reg_val, reg_src = _read_windows_registry_env(env_name)
    if reg_val:
        return reg_val, reg_src

    local_cfg = _read_local_config()
    local_val = local_cfg.get(local_key)
    if isinstance(local_val, str) and local_val.strip():
        return local_val.strip(), "local_user_config"

    return default, ("default" if default is not None else None)


def resolve_api_key() -> Tuple[Optional[str], Optional[str]]:
    return resolve_setting("DEEPSEEK_API_KEY", "deepseek_api_key", None)


def resolve_base_url() -> str:
    url, _ = resolve_setting("DEEPSEEK_BASE_URL", "deepseek_base_url", DEFAULT_BASE_URL)
    return (url or DEFAULT_BASE_URL).rstrip("/")


def redact(text: str, secret: Optional[str]) -> str:
    if not secret:
        return text
    return text.replace(secret, "[REDACTED]")


def validate_requested_model(
    model: str,
    *,
    require_vision: bool = False,
    allow_deprecated: bool = False,
) -> Optional[str]:
    """Return an error string if the model is disallowed, or None if permitted."""
    m = model.strip()
    if not m:
        return "Empty --model ID. Run `deepseek_bridge.py models` and specify an explicit model ID."
    low = m.lower()
    if require_vision and low in TEXT_ONLY_MODELS:
        return (
            f"Model '{m}' is text-only and does not support image input. "
            f"Choose a multimodal DeepSeek model (e.g., '{RECOMMENDED_MODEL}')."
        )
    if low in DEPRECATED_MODELS and not allow_deprecated:
        return (
            f"Blocked deprecated model '{m}': {DEPRECATED_MODELS[low]} "
            f"Use '{RECOMMENDED_MODEL}' (or explicitly pass --allow-deprecated-model if the user specifically insisted)."
        )
    return None


def describe_model(model_id: str) -> Dict[str, Any]:
    low = model_id.lower()
    is_deprecated = low in DEPRECATED_MODELS
    supports_vision = low not in TEXT_ONLY_MODELS
    is_recommended = low == RECOMMENDED_MODEL
    note = DEPRECATED_MODELS.get(
        low,
        "Recommended multimodal + reasoning model for code/image review and repetitive batch work."
        if is_recommended
        else "Available DeepSeek model.",
    )
    return {
        "id": model_id,
        "recommended": is_recommended,
        "vision": supports_vision,
        "deprecated": is_deprecated,
        "note": note,
    }


def load_text_or_file(value: Optional[str]) -> str:
    if not value:
        return ""
    if value.startswith("@"):
        p = Path(value[1:])
        return p.read_text(encoding="utf-8", errors="replace")
    return value


def detect_image_mime(path: Path) -> Optional[str]:
    """Detect image MIME type from magic bytes first, falling back to extension."""
    try:
        head = path.read_bytes()[:16]
    except OSError:
        return None
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if head.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "image/webp"
    return ALLOWED_IMAGE_MIMES.get(path.suffix.lower())


def encode_image_data_url(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Image file not found: {path}")
    size = path.stat().st_size
    if size > MAX_INLINE_IMAGE_BYTES:
        raise ValueError(
            f"Image '{path.name}' is {size / (1024 * 1024):.1f} MiB, exceeding the "
            f"{MAX_INLINE_IMAGE_BYTES // (1024 * 1024)} MiB inline limit."
        )
    mime = detect_image_mime(path)
    if not mime:
        raise ValueError(
            f"Unsupported image format for '{path.name}'. Supported: PNG, JPEG, WebP, GIF."
        )
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def api_request(
    method: str,
    endpoint: str,
    api_key: str,
    payload: Optional[Dict[str, Any]] = None,
    timeout: int = 180,
    retries: int = 3,
) -> Dict[str, Any]:
    base_url = resolve_base_url()
    url = f"{base_url}/{endpoint.lstrip('/')}"
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    last_err: Optional[Exception] = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", errors="replace")[:800]
            except Exception:
                pass
            body = redact(body, api_key)
            retryable = e.code in (429, 500, 502, 503, 504)
            last_err = RuntimeError(f"HTTP {e.code} from DeepSeek API: {body}")
            if retryable and attempt < retries:
                time.sleep(min(2 ** attempt, 10))
                continue
            raise last_err from None
        except urllib.error.URLError as e:
            last_err = RuntimeError(f"Network error contacting DeepSeek API: {redact(str(e.reason), api_key)}")
            if attempt < retries:
                time.sleep(min(2 ** attempt, 10))
                continue
            raise last_err from None
        except TimeoutError:
            last_err = RuntimeError(f"DeepSeek API request timed out after {timeout}s.")
            if attempt < retries:
                time.sleep(min(2 ** attempt, 10))
                continue
            raise last_err from None

    raise last_err or RuntimeError("DeepSeek API request failed.")


def extract_message_content(resp: Dict[str, Any]) -> Tuple[str, Optional[str]]:
    choices = resp.get("choices") or []
    if not choices:
        return "", None
    msg = choices[0].get("message") or {}
    content = msg.get("content") or ""
    reasoning = msg.get("reasoning_content")
    return content, reasoning


def cmd_status(_args: argparse.Namespace) -> int:
    key, source = resolve_api_key()
    info = {
        "configured": bool(key),
        "key_source": source if key else None,
        "base_url": resolve_base_url(),
        "model_policy": "explicit --model required per call after user confirmation; deprecated models blocked by default",
        "recommended_model": RECOMMENDED_MODEL,
        "default_reasoning_effort": DEFAULT_REASONING_EFFORT,
        "supported_reasoning_efforts": list(ALLOWED_REASONING_EFFORTS),
        "deprecated_models_blocked_by_default": sorted(DEPRECATED_MODELS.keys()),
        "allowed_scopes": [
            "verify-code (final swarm code verification only)",
            "verify-image (final swarm image/screenshot verification only)",
            "batch (high-concurrency repetitive batch work only)",
        ],
    }
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


def cmd_models(args: argparse.Namespace) -> int:
    key, _ = resolve_api_key()
    if not key:
        print(
            json.dumps(
                {
                    "configured": False,
                    "error": "DEEPSEEK_API_KEY is not configured. Optional DeepSeek bridge is inactive.",
                },
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1
    resp = api_request("GET", "models", key, timeout=args.timeout, retries=1)
    ids = [m.get("id") for m in resp.get("data", []) if isinstance(m, dict) and m.get("id")]
    details = [describe_model(mid) for mid in ids]
    details.sort(key=lambda d: (not d["recommended"], d["deprecated"], d["id"]))
    print(
        json.dumps(
            {
                "base_url": resolve_base_url(),
                "models": [d["id"] for d in details],
                "details": details,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def _collect_code_bundle(files: List[str], diff_path: Optional[str], git_diff_dir: Optional[str], max_chars: int) -> str:
    sections: List[str] = []
    total = 0

    if diff_path:
        p = Path(diff_path)
        text = p.read_text(encoding="utf-8", errors="replace")
        sections.append(f"### Diff File: {p.name}\n```diff\n{text}\n```")
        total += len(text)

    if git_diff_dir:
        proc = subprocess.run(
            ["git", "-C", git_diff_dir, "diff", "--unified=3"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if proc.stdout.strip():
            sections.append(f"### Git Diff ({git_diff_dir})\n```diff\n{proc.stdout}\n```")
            total += len(proc.stdout)

    for f in files:
        p = Path(f)
        if not p.is_file():
            sections.append(f"### File: {f}\n[MISSING FILE]")
            continue
        raw = p.read_bytes()
        if b"\x00" in raw[:4096]:
            sections.append(f"### File: {p}\n[SKIPPED: binary file]")
            continue
        text = raw.decode("utf-8", errors="replace")
        remaining = max_chars - total
        if remaining <= 0:
            sections.append(f"### File: {p}\n[TRUNCATED: max_chars budget reached]")
            continue
        if len(text) > remaining:
            text = text[:remaining] + "\n... [TRUNCATED]"
        numbered = "\n".join(f"{i + 1}: {line}" for i, line in enumerate(text.splitlines()))
        sections.append(f"### File: {p}\n```\n{numbered}\n```")
        total += len(text)

    return "\n\n".join(sections)


def cmd_verify_code(args: argparse.Namespace) -> int:
    key, _ = resolve_api_key()
    if not key:
        print("ERROR: DEEPSEEK_API_KEY is not configured. Skipping optional DeepSeek code review.", file=sys.stderr)
        return 1

    err = validate_requested_model(
        args.model,
        require_vision=False,
        allow_deprecated=args.allow_deprecated_model,
    )
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2

    if not args.files and not args.diff and not args.git_diff:
        print("ERROR: Provide at least one of --files, --diff, or --git-diff.", file=sys.stderr)
        return 2

    model = args.model.strip()
    bundle = _collect_code_bundle(args.files or [], args.diff, args.git_diff, args.max_chars)
    criteria = load_text_or_file(args.criteria)
    style_contract = ""
    if args.style_contract:
        sc = Path(args.style_contract)
        if sc.is_file():
            style_contract = sc.read_text(encoding="utf-8", errors="replace")

    system_prompt = (
        "You are an independent final-stage CODE reviewer for a swarm.L project.\n"
        "Scope: Review ONLY the provided source code / diff for correctness, bugs, edge cases, "
        "security risks, regressions, maintainability, and adherence to acceptance criteria.\n"
        "Do NOT invent runtime test outputs you did not observe.\n"
        "Output concise Markdown starting with an exact verdict line:\n"
        "VERDICT: PASS\n"
        "or\n"
        "VERDICT: FAIL\n"
        "Followed by:\n"
        "1. Summary (2-4 bullets)\n"
        "2. Findings grouped by severity (P0 Blocker / P1 Major / P2 Minor) with exact file paths, line numbers, and concrete fixes (or 'None').\n"
        "3. Criteria checklist (PASS/FAIL per criterion)."
    )

    user_parts = []
    if criteria:
        user_parts.append(f"## Acceptance Criteria\n{criteria}")
    if style_contract:
        user_parts.append(f"## Technical & Style Contract\n{style_contract}")
    user_parts.append(f"## Code Under Final Review\n{bundle}")

    effort = args.reasoning_effort
    payload: Dict[str, Any] = {
        "model": model,
        "reasoning_effort": effort,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "\n\n".join(user_parts)},
        ],
    }

    resp = api_request("POST", "chat/completions", key, payload=payload, timeout=args.timeout)
    content, _ = extract_message_content(resp)
    usage = resp.get("usage") or {}

    header = (
        f"<!-- DeepSeek Optional Code Review | model={model} | "
        f"reasoning_effort={effort} | usage={json.dumps(usage)} -->\n"
    )
    report = header + content.strip() + "\n"

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report, encoding="utf-8")
        print(
            json.dumps(
                {
                    "status": "ok",
                    "model": model,
                    "reasoning_effort": effort,
                    "output": str(out_path),
                    "usage": usage,
                },
                ensure_ascii=False,
            )
        )
    else:
        print(report)

    if args.fail_on_reject and "VERDICT: FAIL" in content.upper():
        return 2
    return 0


def cmd_verify_image(args: argparse.Namespace) -> int:
    key, _ = resolve_api_key()
    if not key:
        print("ERROR: DEEPSEEK_API_KEY is not configured. Skipping optional DeepSeek image review.", file=sys.stderr)
        return 1

    err = validate_requested_model(
        args.model,
        require_vision=True,
        allow_deprecated=args.allow_deprecated_model,
    )
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2

    model = args.model.strip()
    criteria = load_text_or_file(args.criteria)
    style_contract = ""
    if args.style_contract:
        sc = Path(args.style_contract)
        if sc.is_file():
            style_contract = sc.read_text(encoding="utf-8", errors="replace")

    system_prompt = (
        "You are an independent final-stage VISUAL / IMAGE reviewer for a swarm.L project.\n"
        "Scope: Inspect ONLY the provided images / UI screenshots / render previews against visual "
        "quality, layout integrity, alignment, readability, visual artifacts, and the style contract.\n"
        "Output concise Markdown starting with an exact verdict line:\n"
        "VERDICT: PASS\n"
        "or\n"
        "VERDICT: FAIL\n"
        "Followed by:\n"
        "1. Visual Summary (2-4 bullets)\n"
        "2. Findings grouped by severity (P0 Blocker / P1 Major / P2 Minor), referencing the exact image filename and visual region.\n"
        "3. Style & Visual Criteria checklist."
    )

    text_blocks = []
    if criteria:
        text_blocks.append(f"## Visual Acceptance Criteria\n{criteria}")
    if style_contract:
        text_blocks.append(f"## Style Contract\n{style_contract}")
    text_blocks.append(
        "## Images Attached\n"
        + "\n".join(f"- Image {idx + 1}: {Path(p).name}" for idx, p in enumerate(args.images))
    )

    user_content: List[Dict[str, Any]] = [{"type": "text", "text": "\n\n".join(text_blocks)}]
    for img_path_str in args.images:
        data_url = encode_image_data_url(Path(img_path_str))
        user_content.append({"type": "image_url", "image_url": {"url": data_url}})

    effort = args.reasoning_effort
    payload: Dict[str, Any] = {
        "model": model,
        "reasoning_effort": effort,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
    }

    resp = api_request("POST", "chat/completions", key, payload=payload, timeout=args.timeout)
    content, _ = extract_message_content(resp)
    usage = resp.get("usage") or {}

    header = (
        f"<!-- DeepSeek Optional Image Review | model={model} | "
        f"reasoning_effort={effort} | images={len(args.images)} | usage={json.dumps(usage)} -->\n"
    )
    report = header + content.strip() + "\n"

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report, encoding="utf-8")
        print(
            json.dumps(
                {
                    "status": "ok",
                    "model": model,
                    "reasoning_effort": effort,
                    "images": len(args.images),
                    "output": str(out_path),
                    "usage": usage,
                },
                ensure_ascii=False,
            )
        )
    else:
        print(report)

    if args.fail_on_reject and "VERDICT: FAIL" in content.upper():
        return 2
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    key, _ = resolve_api_key()
    if not key:
        print("ERROR: DEEPSEEK_API_KEY is not configured. Skipping optional DeepSeek batch execution.", file=sys.stderr)
        return 1

    err = validate_requested_model(
        args.model,
        require_vision=False,
        allow_deprecated=args.allow_deprecated_model,
    )
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2

    input_path = Path(args.input)
    output_path = Path(args.output)
    if not input_path.is_file():
        print(f"ERROR: Batch input JSONL not found: {input_path}", file=sys.stderr)
        return 2

    model = args.model.strip()
    effort = args.reasoning_effort
    system_prompt = load_text_or_file(args.system)
    concurrency = max(1, min(args.concurrency, 32))

    tasks: List[Dict[str, Any]] = []
    for idx, line in enumerate(input_path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        item = json.loads(stripped)
        if "id" not in item:
            item["id"] = f"item-{idx}"
        tasks.append(item)

    done_ids = set()
    if args.resume and output_path.is_file():
        for line in output_path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                if rec.get("ok") and rec.get("id") is not None:
                    done_ids.add(str(rec["id"]))
            except Exception:
                continue

    pending = [t for t in tasks if str(t["id"]) not in done_ids]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not args.resume and output_path.exists():
        output_path.unlink()

    write_lock = threading.Lock()
    succeeded = 0
    failed = 0

    def run_one(item: Dict[str, Any]) -> Dict[str, Any]:
        item_id = str(item["id"])
        prompt_text = str(item.get("prompt", ""))
        item_images = item.get("images") or []
        item_model = str(item.get("model") or model).strip()
        item_effort = str(item.get("reasoning_effort") or effort).strip().lower()
        if item_effort not in ALLOWED_REASONING_EFFORTS:
            return {
                "id": item_id,
                "ok": False,
                "model": item_model,
                "error": f"Unsupported reasoning_effort '{item_effort}'. Allowed: {', '.join(ALLOWED_REASONING_EFFORTS)}.",
            }

        item_err = validate_requested_model(
            item_model,
            require_vision=bool(item_images),
            allow_deprecated=args.allow_deprecated_model,
        )
        if item_err:
            return {"id": item_id, "ok": False, "model": item_model, "error": item_err}

        messages: List[Dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        if item_images:
            content_parts: List[Dict[str, Any]] = [{"type": "text", "text": prompt_text}]
            for img in item_images:
                content_parts.append({"type": "image_url", "image_url": {"url": encode_image_data_url(Path(img))}})
            messages.append({"role": "user", "content": content_parts})
        else:
            messages.append({"role": "user", "content": prompt_text})

        payload: Dict[str, Any] = {
            "model": item_model,
            "reasoning_effort": item_effort,
            "messages": messages,
        }
        try:
            resp = api_request("POST", "chat/completions", key, payload=payload, timeout=args.timeout, retries=args.retries)
            content, _ = extract_message_content(resp)
            return {
                "id": item_id,
                "ok": True,
                "model": item_model,
                "reasoning_effort": item_effort,
                "content": content,
                "usage": resp.get("usage") or {},
            }
        except Exception as exc:
            return {"id": item_id, "ok": False, "model": item_model, "reasoning_effort": item_effort, "error": redact(str(exc), key)}

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        future_map = {pool.submit(run_one, item): item for item in pending}
        with output_path.open("a", encoding="utf-8") as fh:
            for fut in concurrent.futures.as_completed(future_map):
                result = fut.result()
                if result.get("ok"):
                    succeeded += 1
                else:
                    failed += 1
                with write_lock:
                    fh.write(json.dumps(result, ensure_ascii=False) + "\n")
                    fh.flush()

    summary = {
        "total": len(tasks),
        "skipped_resumed": len(done_ids),
        "executed": len(pending),
        "succeeded": succeeded,
        "failed": failed,
        "concurrency": concurrency,
        "model": model,
        "reasoning_effort": effort,
        "output": str(output_path),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if failed == 0 else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="deepseek_bridge.py",
        description="Optional DeepSeek API bridge for swarm.L (explicit --model required; strictly scoped to code/image final review and high-concurrency repetitive batch work).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Check whether DEEPSEEK_API_KEY is configured (never prints secrets).")
    p_status.set_defaults(func=cmd_status)

    p_models = sub.add_parser("models", help="List available DeepSeek API model IDs with recommendation/deprecation hints.")
    p_models.add_argument("--timeout", type=int, default=30)
    p_models.set_defaults(func=cmd_models)

    p_code = sub.add_parser("verify-code", help="Run optional final swarm CODE verification via DeepSeek API.")
    p_code.add_argument("--model", required=True, help="Explicit user-confirmed DeepSeek model ID (run `models` first).")
    p_code.add_argument(
        "--reasoning-effort",
        choices=ALLOWED_REASONING_EFFORTS,
        default=DEFAULT_REASONING_EFFORT,
        help=f"DeepSeek reasoning effort (default: {DEFAULT_REASONING_EFFORT}).",
    )
    p_code.add_argument("--allow-deprecated-model", action="store_true", help="Explicit opt-in override for deprecated models.")
    p_code.add_argument("--files", nargs="*", help="Source code file paths to review.")
    p_code.add_argument("--diff", help="Path to a unified diff file.")
    p_code.add_argument("--git-diff", help="Git repo path to collect unstaged diff from.")
    p_code.add_argument("--criteria", help="Acceptance criteria text or @path/to/file.md.")
    p_code.add_argument("--style-contract", help="Path to .swarm_l/STYLE_CONTRACT.md.")
    p_code.add_argument("--output", help="Write Markdown review report to file.")
    p_code.add_argument("--max-chars", type=int, default=180000)
    p_code.add_argument("--timeout", type=int, default=180)
    p_code.add_argument("--fail-on-reject", action="store_true", help="Exit with code 2 if VERDICT: FAIL.")
    p_code.set_defaults(func=cmd_verify_code)

    p_img = sub.add_parser("verify-image", help="Run optional final swarm IMAGE/UI screenshot verification via DeepSeek API.")
    p_img.add_argument("--model", required=True, help="Explicit user-confirmed multimodal DeepSeek model ID (run `models` first).")
    p_img.add_argument(
        "--reasoning-effort",
        choices=ALLOWED_REASONING_EFFORTS,
        default=DEFAULT_REASONING_EFFORT,
        help=f"DeepSeek reasoning effort (default: {DEFAULT_REASONING_EFFORT}).",
    )
    p_img.add_argument("--allow-deprecated-model", action="store_true", help="Explicit opt-in override for deprecated models.")
    p_img.add_argument("--images", nargs="+", required=True, help="Local image paths (PNG/JPEG/WebP/GIF).")
    p_img.add_argument("--criteria", help="Visual acceptance criteria text or @path/to/file.md.")
    p_img.add_argument("--style-contract", help="Path to .swarm_l/STYLE_CONTRACT.md.")
    p_img.add_argument("--output", help="Write Markdown visual review report to file.")
    p_img.add_argument("--timeout", type=int, default=180)
    p_img.add_argument("--fail-on-reject", action="store_true", help="Exit with code 2 if VERDICT: FAIL.")
    p_img.set_defaults(func=cmd_verify_image)

    p_batch = sub.add_parser("batch", help="Run high-concurrency repetitive batch tasks via DeepSeek API.")
    p_batch.add_argument("--model", required=True, help="Explicit user-confirmed DeepSeek model ID (run `models` first).")
    p_batch.add_argument(
        "--reasoning-effort",
        choices=ALLOWED_REASONING_EFFORTS,
        default=DEFAULT_REASONING_EFFORT,
        help=f"DeepSeek reasoning effort (default: {DEFAULT_REASONING_EFFORT}).",
    )
    p_batch.add_argument("--allow-deprecated-model", action="store_true", help="Explicit opt-in override for deprecated models.")
    p_batch.add_argument("--input", required=True, help="Input JSONL file (each line: {id, prompt, images?, reasoning_effort?}).")
    p_batch.add_argument("--output", required=True, help="Output JSONL file.")
    p_batch.add_argument("--system", help="Shared system prompt text or @path/to/file.md.")
    p_batch.add_argument("--concurrency", type=int, default=8, help="Max concurrent API requests (1-32, default 8).")
    p_batch.add_argument("--retries", type=int, default=3, help="Retry count for 429/5xx errors.")
    p_batch.add_argument("--timeout", type=int, default=120)
    p_batch.add_argument("--resume", action="store_true", help="Skip task IDs already succeeded in --output.")
    p_batch.set_defaults(func=cmd_batch)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        key, _ = resolve_api_key()
        print(f"ERROR: {redact(str(exc), key)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
