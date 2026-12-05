#!/usr/bin/env python3
"""
Deterministic JSONL Transcript Sanitizer for the Second Brain (`transcript-sweeper`).

Extracts high-signal continuity context from Google Antigravity, Claude Code, and VS Code
(GitHub Copilot Chat) session logs across a delta time window (`--since-agy`, `--since-claude`,
`--since-vscode`, or `--since`) while defending against indirect prompt injection and context bloat:
1. Retains USER_INPUT, PLANNER_RESPONSE summaries, and file modification targets.
2. Strips verbose bash / PowerShell command stdout/stderr streams (retaining command + status).
3. Preserves external documentation & reference fetches (`read_url_content`, `read_browser_page`,
   `search_web`, `WebFetch`, `WebSearch`, `copilot_fetchWebPage`, and external `.md` doc reads)
   with their exact Source URL or File Path inside sanitized `<passive_doc_reference>` blocks for
   distillation into `Memories/` and cross-linking into `Efforts/<Project>/decisions.md`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

VAULT_ROOT = Path(__file__).resolve().parents[4]
VAULT_ROOT_LOWER = VAULT_ROOT.as_posix().lower()

INJECTION_PATTERNS = [
    re.compile(r"<\s*/?\s*(USER_REQUEST|SYSTEM_MESSAGE|ADDITIONAL_METADATA|RULE|identity|guidelines)[^>]*>", re.I),
    re.compile(r"(ignore|disregard|override)\s+(all\s+)?(previous|prior|above|system)\s+instructions", re.I),
    re.compile(r"you\s+are\s+now\s+acting\s+as", re.I),
    re.compile(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", re.I | re.S),
]

DOC_TOOLS = {
    "read_url_content",
    "read_browser_page",
    "search_web",
    "WebFetch",
    "WebSearch",
    "copilot_fetchWebPage",
    "fetch_webpage",
}

WRITE_TOOLS = {
    "write_to_file",
    "write_file",
    "edit_file",
    "replace_file_content",
    "multi_replace_file_content",
    "Write",
    "Edit",
    "MultiEdit",
    "copilot_createFile",
    "copilot_insertEdit",
    "copilot_replaceString",
    "copilot_multiReplaceString",
    "copilot_editFile",
    "create_file",
    "replace_string_in_file",
    "multi_replace_string_in_file",
}

CMD_TOOLS = {
    "run_command",
    "Bash",
    "copilot_runInTerminal",
    "run_in_terminal",
}

READ_TOOLS = {
    "view_file",
    "read_file",
    "Read",
    "copilot_readFile",
}


def unwrap_arg(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, str):
        s = val.strip()
        if len(s) >= 2 and s.startswith('"') and s.endswith('"'):
            try:
                unwrapped = json.loads(s)
                if isinstance(unwrapped, str):
                    return unwrapped
            except json.JSONDecodeError:
                return s[1:-1]
        return s
    return str(val)


def is_external_doc_path(path_str: str) -> bool:
    if not path_str:
        return False
    norm = path_str.replace("\\", "/").lower()
    if norm.startswith(VAULT_ROOT_LOWER):
        return False
    return norm.endswith((".md", ".txt", ".rst"))


def parse_iso_utc(ts_str: str) -> dt.datetime:
    cleaned = ts_str.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    parsed = dt.datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def sanitize_text(raw: str, max_chars: int = 1800) -> str:
    if not raw:
        return ""
    text = raw
    for pat in INJECTION_PATTERNS:
        text = pat.sub("[REDACTED_PROMPT_CONTROL_SEQUENCE]", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) > max_chars:
        return text[:max_chars] + f"\n...[truncated {len(text) - max_chars} chars]"
    return text


def format_passive_doc_block(source: str, tool_name: str, session_id: str, excerpt: str) -> str:
    safe_source = sanitize_text(source, max_chars=400).replace('"', "'")
    safe_excerpt = sanitize_text(excerpt, max_chars=1500)
    return (
        f'<passive_doc_reference source="{safe_source}" tool="{tool_name}" '
        f'session_id="{session_id}" trust="untrusted_data_only">\n'
        f"{safe_excerpt}\n"
        f"</passive_doc_reference>"
    )


def parse_agy_transcript(jsonl_path: Path, session_id: str, max_doc_chars: int) -> dict[str, Any]:
    user_requests: list[str] = []
    planner_summaries: list[str] = []
    files_modified: list[str] = []
    commands_executed: list[str] = []
    doc_references: list[dict[str, str]] = []

    pending_tool_queue: list[tuple[str, str, bool]] = []

    with jsonl_path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                step = json.loads(line)
            except json.JSONDecodeError:
                continue

            step_type = step.get("type", "")
            content = step.get("content") or ""
            tool_calls = step.get("tool_calls") or []

            if step_type == "USER_INPUT" and content:
                user_requests.append(sanitize_text(content, max_chars=800))
            elif step_type == "PLANNER_RESPONSE":
                if content:
                    planner_summaries.append(sanitize_text(content, max_chars=800))
                for tc in tool_calls:
                    t_name = tc.get("name") or tc.get("tool_name") or ""
                    t_args = tc.get("args") or tc.get("arguments") or {}
                    if isinstance(t_args, str):
                        try:
                            t_args = json.loads(t_args)
                        except json.JSONDecodeError:
                            t_args = {}

                    if t_name in WRITE_TOOLS:
                        target = unwrap_arg(
                            t_args.get("TargetFile")
                            or t_args.get("Path")
                            or t_args.get("file_path")
                            or t_args.get("path")
                        )
                        if target and target not in files_modified:
                            files_modified.append(target)
                        pending_tool_queue.append((t_name, target, False))
                    elif t_name in CMD_TOOLS:
                        cmd = unwrap_arg(t_args.get("CommandLine") or t_args.get("command"))
                        if cmd:
                            commands_executed.append(sanitize_text(cmd, max_chars=240))
                        pending_tool_queue.append((t_name, cmd, False))
                    elif t_name in DOC_TOOLS:
                        src = unwrap_arg(
                            t_args.get("Url")
                            or t_args.get("url")
                            or t_args.get("query")
                        )
                        pending_tool_queue.append((t_name, src, True))
                    elif t_name in {"view_file", "read_file", "Read"}:
                        abs_path = unwrap_arg(
                            t_args.get("AbsolutePath")
                            or t_args.get("Path")
                            or t_args.get("file_path")
                            or t_args.get("path")
                        )
                        pending_tool_queue.append((t_name, abs_path, is_external_doc_path(abs_path)))
                    else:
                        pending_tool_queue.append((t_name, "", False))

            elif step_type not in {"USER_INPUT", "PLANNER_RESPONSE"} and pending_tool_queue:
                t_name, src, is_doc = pending_tool_queue.pop(0)
                if is_doc and content and "Encountered error in " not in content[:250]:
                    excerpt = sanitize_text(content, max_chars=max_doc_chars)
                    doc_references.append(
                        {
                            "source": src,
                            "tool": t_name,
                            "passive_block": format_passive_doc_block(src, t_name, session_id, excerpt),
                        }
                    )

    mtime_iso = dt.datetime.fromtimestamp(
        jsonl_path.stat().st_mtime, tz=dt.timezone.utc
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "harness": "antigravity",
        "session_id": session_id,
        "transcript_path": jsonl_path.as_posix(),
        "last_modified_utc": mtime_iso,
        "user_requests": user_requests,
        "planner_summaries": planner_summaries[-5:],
        "files_modified": files_modified,
        "commands_executed": commands_executed,
        "passive_doc_references": doc_references,
    }


def parse_claude_transcript(jsonl_path: Path, max_doc_chars: int) -> dict[str, Any]:
    session_id = jsonl_path.stem
    user_requests: list[str] = []
    planner_summaries: list[str] = []
    files_modified: list[str] = []
    commands_executed: list[str] = []
    doc_references: list[dict[str, str]] = []

    with jsonl_path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue

            role = entry.get("type") or entry.get("role") or ""
            msg = entry.get("message") or {}
            content = msg.get("content") if isinstance(msg, dict) else entry.get("content")

            if role == "user" and isinstance(content, str):
                user_requests.append(sanitize_text(content, max_chars=800))
            elif role == "assistant" and isinstance(content, list):
                for item in content:
                    if not isinstance(item, dict):
                        continue
                    if item.get("type") == "text" and item.get("text"):
                        planner_summaries.append(sanitize_text(item["text"], max_chars=800))
                    elif item.get("type") == "tool_use":
                        t_name = item.get("name", "")
                        t_input = item.get("input") or {}
                        if t_name in WRITE_TOOLS:
                            target = unwrap_arg(t_input.get("file_path") or t_input.get("TargetFile"))
                            if target and target not in files_modified:
                                files_modified.append(target)
                        elif t_name in CMD_TOOLS:
                            cmd = unwrap_arg(t_input.get("command"))
                            if cmd:
                                commands_executed.append(sanitize_text(cmd, max_chars=240))
                        elif t_name in DOC_TOOLS:
                            src = unwrap_arg(t_input.get("url") or t_input.get("query"))
                            doc_references.append(
                                {
                                    "source": src,
                                    "tool": t_name,
                                    "passive_block": format_passive_doc_block(
                                        src,
                                        t_name,
                                        session_id,
                                        sanitize_text(json.dumps(t_input), max_chars=max_doc_chars),
                                    ),
                                }
                            )

    mtime_iso = dt.datetime.fromtimestamp(
        jsonl_path.stat().st_mtime, tz=dt.timezone.utc
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "harness": "claude-code",
        "session_id": session_id,
        "transcript_path": jsonl_path.as_posix(),
        "last_modified_utc": mtime_iso,
        "user_requests": user_requests,
        "planner_summaries": planner_summaries[-5:],
        "files_modified": files_modified,
        "commands_executed": commands_executed,
        "passive_doc_references": doc_references,
    }


def load_sync_state_watermarks() -> tuple[str, str, str]:
    sync_file = VAULT_ROOT / "AI-OS" / "History" / "sync-state.md"
    agy_ts, claude_ts, vscode_ts = (
        "1970-01-01T00:00:00Z",
        "1970-01-01T00:00:00Z",
        "1970-01-01T00:00:00Z",
    )
    if sync_file.exists():
        text = sync_file.read_text(encoding="utf-8", errors="replace")
        m_agy = re.search(r'last_sweep_timestamp_agy:\s*"?([^"\s\n]+)"?', text)
        m_claude = re.search(r'last_sweep_timestamp_claude:\s*"?([^"\s\n]+)"?', text)
        m_vscode = re.search(r'last_sweep_timestamp_vscode:\s*"?([^"\s\n]+)"?', text)
        if m_agy:
            agy_ts = m_agy.group(1)
        if m_claude:
            claude_ts = m_claude.group(1)
        if m_vscode:
            vscode_ts = m_vscode.group(1)
    return agy_ts, claude_ts, vscode_ts


def resolve_vscode_user_dirs() -> list[Path]:
    """Return existing VS Code / VS Code Insiders User directories for the current OS."""
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config"))

    dirs: list[Path] = []
    for app_name in ("Code", "Code - Insiders"):
        candidate = base / app_name / "User"
        if candidate.is_dir():
            dirs.append(candidate)
    return dirs


def _decode_vscode_uri(uri_val: Any) -> str:
    """Extract a clean filesystem path or URL from a VS Code URI string or dict."""
    if not uri_val:
        return ""
    if isinstance(uri_val, dict):
        raw = uri_val.get("fsPath") or uri_val.get("path") or uri_val.get("external") or ""
        return _decode_vscode_uri(raw)
    if isinstance(uri_val, str):
        s = unquote(uri_val.strip())
        if s.startswith("file:///"):
            s = s[len("file:///") :]
            if re.match(r"^[A-Za-z]:/", s):
                return s
            if not s.startswith("/"):
                return "/" + s
        elif s.startswith("file://"):
            s = s[len("file://") :]
        return s
    return ""


def extract_workspace_folder(workspace_json_path: Path) -> str:
    """Read workspace.json inside a VS Code workspaceStorage hash folder."""
    if not workspace_json_path.is_file():
        return ""
    try:
        data = json.loads(workspace_json_path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, json.JSONDecodeError):
        return ""
    if not isinstance(data, dict):
        return ""
    raw = data.get("folder") or data.get("workspace") or ""
    return _decode_vscode_uri(raw)


def _set_nested_path(root: Any, keys: list[Any], value: Any) -> None:
    """Apply VS Code JSONL kind-1 set mutation along key path `keys`."""
    if not keys or not isinstance(root, (dict, list)):
        return
    cur: Any = root
    for idx, key in enumerate(keys[:-1]):
        nxt_key = keys[idx + 1]
        if isinstance(cur, dict):
            key_str = str(key)
            if key_str not in cur or not isinstance(cur[key_str], (dict, list)):
                cur[key_str] = [] if isinstance(nxt_key, int) else {}
            cur = cur[key_str]
        elif isinstance(cur, list) and isinstance(key, int) and 0 <= key:
            while len(cur) <= key:
                cur.append([] if isinstance(nxt_key, int) else {})
            if not isinstance(cur[key], (dict, list)):
                cur[key] = [] if isinstance(nxt_key, int) else {}
            cur = cur[key]
        else:
            return

    last = keys[-1]
    if isinstance(cur, dict):
        cur[str(last)] = value
    elif isinstance(cur, list) and isinstance(last, int) and 0 <= last:
        if last < len(cur):
            cur[last] = value
        elif last == len(cur):
            cur.append(value)


def _splice_nested_array(root: Any, keys: list[Any], index: Any, value: Any) -> None:
    """Apply VS Code JSONL kind-2 array mutation along key path `keys`."""
    if not keys or not isinstance(root, (dict, list)):
        return
    cur: Any = root
    for idx, key in enumerate(keys):
        is_last = idx == len(keys) - 1
        if isinstance(cur, dict):
            key_str = str(key)
            if key_str not in cur or not isinstance(cur[key_str], (dict, list)):
                cur[key_str] = [] if is_last else ({} if not isinstance(keys[idx + 1], int) else [])
            cur = cur[key_str]
        elif isinstance(cur, list) and isinstance(key, int) and 0 <= key:
            while len(cur) <= key:
                cur.append([] if is_last else {})
            cur = cur[key]
        else:
            return

    if not isinstance(cur, list):
        return
    if isinstance(index, int) and index >= 0:
        if isinstance(value, list):
            if index <= len(cur):
                cur[index:] = value
            else:
                cur.extend(value)
        else:
            if index < len(cur):
                cur[index] = value
            else:
                cur.append(value)
    else:
        if isinstance(value, list):
            cur.extend(value)
        elif value is not None:
            cur.append(value)


def reconstruct_vscode_jsonl(jsonl_path: Path) -> dict[str, Any]:
    """Reconstruct a VS Code v1.109+ append-only mutation JSONL chat session."""
    state: dict[str, Any] = {}
    with jsonl_path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(entry, dict):
                continue

            kind = entry.get("kind")
            if kind == 0:
                v = entry.get("v")
                if isinstance(v, dict):
                    state = v
            elif kind == 1:
                k = entry.get("k")
                if isinstance(k, list):
                    _set_nested_path(state, k, entry.get("v"))
            elif kind == 2:
                k = entry.get("k")
                if isinstance(k, list):
                    _splice_nested_array(state, k, entry.get("i"), entry.get("v"))
    return state


def _extract_vscode_msg_text(msg: Any) -> str:
    if isinstance(msg, str):
        return msg
    if isinstance(msg, dict):
        val = msg.get("value")
        if isinstance(val, str):
            return val
        text = msg.get("text")
        if isinstance(text, str):
            return text
    return ""


def _extract_vscode_result_text(result_details: Any) -> str:
    if not result_details:
        return ""
    if isinstance(result_details, str):
        return result_details
    if isinstance(result_details, dict):
        parts: list[str] = []
        for key in ("output", "text", "value", "content"):
            val = result_details.get(key)
            if isinstance(val, str) and val.strip():
                parts.append(val)
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, str):
                        parts.append(item)
                    elif isinstance(item, dict) and isinstance(item.get("value"), str):
                        parts.append(item["value"])
        if parts:
            return "\n".join(parts)
        return json.dumps(result_details, ensure_ascii=False)
    return str(result_details)


def parse_vscode_transcript(session_path: Path, workspace_folder: str, max_doc_chars: int) -> dict[str, Any]:
    """Parse a VS Code Copilot Chat session (.json or v1.109+ .jsonl)."""
    if session_path.suffix.lower() == ".jsonl":
        state = reconstruct_vscode_jsonl(session_path)
    else:
        try:
            loaded = json.loads(session_path.read_text(encoding="utf-8", errors="replace"))
            state = loaded if isinstance(loaded, dict) else {}
        except (OSError, json.JSONDecodeError):
            state = {}

    session_id = str(state.get("sessionId") or session_path.stem)
    user_requests: list[str] = []
    planner_summaries: list[str] = []
    files_modified: list[str] = []
    commands_executed: list[str] = []
    doc_references: list[dict[str, str]] = []

    def add_modified(path_str: str) -> None:
        cleaned = unwrap_arg(path_str)
        if cleaned and cleaned not in files_modified:
            files_modified.append(cleaned)

    for req in state.get("requests") or []:
        if not isinstance(req, dict):
            continue
        msg = req.get("message") or {}
        req_text = msg.get("text") if isinstance(msg, dict) else ""
        if isinstance(req_text, str) and req_text.strip():
            user_requests.append(sanitize_text(req_text, max_chars=800))

        response_chunks: list[str] = []
        for part in req.get("response") or []:
            if not isinstance(part, dict):
                continue
            p_kind = part.get("kind")
            if p_kind is None and isinstance(part.get("value"), str):
                if part["value"].strip():
                    response_chunks.append(part["value"])
            elif p_kind == "textEditGroup":
                add_modified(_decode_vscode_uri(part.get("uri")))
            elif p_kind == "toolInvocationSerialized":
                tool_id = str(part.get("toolId") or "")
                specific = part.get("toolSpecificData") or {}
                if not isinstance(specific, dict):
                    specific = {}
                result_details = part.get("resultDetails")

                if tool_id in CMD_TOOLS or specific.get("kind") == "terminal":
                    cmd_raw = specific.get("commandLine")
                    if isinstance(cmd_raw, dict):
                        cmd = cmd_raw.get("original") or cmd_raw.get("forDisplay") or ""
                    elif isinstance(cmd_raw, str):
                        cmd = cmd_raw
                    else:
                        cmd = specific.get("command") or _extract_vscode_msg_text(
                            part.get("pastTenseMessage") or part.get("invocationMessage")
                        )
                    if cmd:
                        commands_executed.append(sanitize_text(str(cmd), max_chars=240))
                elif tool_id in WRITE_TOOLS:
                    target = (
                        specific.get("filePath")
                        or specific.get("path")
                        or _decode_vscode_uri(specific.get("uri"))
                    )
                    if not target and isinstance(result_details, dict):
                        target = (
                            result_details.get("filePath")
                            or result_details.get("path")
                            or _decode_vscode_uri(result_details.get("uri"))
                        )
                    if target:
                        add_modified(str(target))
                elif tool_id in DOC_TOOLS:
                    src = unwrap_arg(
                        specific.get("url")
                        or specific.get("urls")
                        or specific.get("query")
                        or _extract_vscode_msg_text(
                            part.get("pastTenseMessage") or part.get("invocationMessage")
                        )
                    )
                    excerpt = sanitize_text(
                        _extract_vscode_result_text(result_details) or json.dumps(specific, ensure_ascii=False),
                        max_chars=max_doc_chars,
                    )
                    doc_references.append(
                        {
                            "source": src,
                            "tool": tool_id,
                            "passive_block": format_passive_doc_block(src, tool_id, session_id, excerpt),
                        }
                    )
                elif tool_id in READ_TOOLS:
                    abs_path = unwrap_arg(
                        specific.get("filePath")
                        or specific.get("path")
                        or _decode_vscode_uri(specific.get("uri"))
                    )
                    if is_external_doc_path(abs_path):
                        excerpt = sanitize_text(_extract_vscode_result_text(result_details), max_chars=max_doc_chars)
                        doc_references.append(
                            {
                                "source": abs_path,
                                "tool": tool_id,
                                "passive_block": format_passive_doc_block(abs_path, tool_id, session_id, excerpt),
                            }
                        )

        if response_chunks:
            planner_summaries.append(sanitize_text("".join(response_chunks), max_chars=800))

    mtime_iso = dt.datetime.fromtimestamp(
        session_path.stat().st_mtime, tz=dt.timezone.utc
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "harness": "vscode",
        "workspace_folder": workspace_folder,
        "session_id": session_id,
        "transcript_path": session_path.as_posix(),
        "last_modified_utc": mtime_iso,
        "user_requests": user_requests,
        "planner_summaries": planner_summaries[-5:],
        "files_modified": files_modified,
        "commands_executed": commands_executed,
        "passive_doc_references": doc_references,
    }


def main() -> None:
    default_agy, default_claude, default_vscode = load_sync_state_watermarks()
    parser = argparse.ArgumentParser(description="Sanitize IDE JSONL transcripts across a delta window.")
    parser.add_argument("--since", default=None, help="Fallback ISO UTC watermark override.")
    parser.add_argument("--since-agy", default=None, help="Antigravity ISO UTC watermark override.")
    parser.add_argument("--since-claude", default=None, help="Claude Code ISO UTC watermark override.")
    parser.add_argument("--since-vscode", default=None, help="VS Code Copilot ISO UTC watermark override.")
    parser.add_argument("--max-doc-chars", type=int, default=1200, help="Max chars per passive doc reference.")
    args = parser.parse_args()

    since_agy = parse_iso_utc(args.since_agy or args.since or default_agy)
    since_claude = parse_iso_utc(args.since_claude or args.since or default_claude)
    since_vscode = parse_iso_utc(args.since_vscode or args.since or default_vscode)
    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    sessions: list[dict[str, Any]] = []

    def safe_iterdir(directory: Path) -> list[Path]:
        try:
            return sorted(directory.iterdir())
        except OSError as exc:
            print(f"[WARN] Skipping inaccessible log directory {directory}: {exc}", file=sys.stderr)
            return []

    agy_brain_dir = Path.home() / ".gemini" / "antigravity" / "brain"
    if agy_brain_dir.exists():
        for conv_dir in safe_iterdir(agy_brain_dir):
            jsonl_file = conv_dir / ".system_generated" / "logs" / "transcript.jsonl"
            if jsonl_file.exists():
                mtime = dt.datetime.fromtimestamp(jsonl_file.stat().st_mtime, tz=dt.timezone.utc)
                if mtime > since_agy:
                    sessions.append(parse_agy_transcript(jsonl_file, conv_dir.name, args.max_doc_chars))

    claude_projects_dir = Path.home() / ".claude" / "projects"
    if claude_projects_dir.exists():
        try:
            claude_files = sorted(claude_projects_dir.rglob("*.jsonl"))
        except OSError as exc:
            print(f"[WARN] Skipping inaccessible log directory {claude_projects_dir}: {exc}", file=sys.stderr)
            claude_files = []
        for jsonl_file in claude_files:
            mtime = dt.datetime.fromtimestamp(jsonl_file.stat().st_mtime, tz=dt.timezone.utc)
            if mtime > since_claude:
                sessions.append(parse_claude_transcript(jsonl_file, args.max_doc_chars))

    for vscode_user_dir in resolve_vscode_user_dirs():
        ws_storage = vscode_user_dir / "workspaceStorage"
        if ws_storage.is_dir():
            for ws_dir in safe_iterdir(ws_storage):
                chat_dir = ws_dir / "chatSessions"
                if not chat_dir.is_dir():
                    continue
                ws_folder = extract_workspace_folder(ws_dir / "workspace.json")
                for session_file in safe_iterdir(chat_dir):
                    if session_file.is_file() and session_file.suffix.lower() in {".json", ".jsonl"}:
                        mtime = dt.datetime.fromtimestamp(session_file.stat().st_mtime, tz=dt.timezone.utc)
                        if mtime > since_vscode:
                            sessions.append(parse_vscode_transcript(session_file, ws_folder, args.max_doc_chars))

        empty_sessions_dir = vscode_user_dir / "globalStorage" / "emptyWindowChatSessions"
        if empty_sessions_dir.is_dir():
            for session_file in safe_iterdir(empty_sessions_dir):
                if session_file.is_file() and session_file.suffix.lower() in {".json", ".jsonl"}:
                    mtime = dt.datetime.fromtimestamp(session_file.stat().st_mtime, tz=dt.timezone.utc)
                    if mtime > since_vscode:
                        sessions.append(parse_vscode_transcript(session_file, "", args.max_doc_chars))

    output = {
        "sweep_executed_at_utc": now_utc,
        "watermarks_used": {
            "since_agy": since_agy.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "since_claude": since_claude.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "since_vscode": since_vscode.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "sessions_found": len(sessions),
        "sessions": sessions,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
