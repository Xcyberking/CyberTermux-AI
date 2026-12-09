"""CyberTermux AI: localhost-only MCP server with workspace-scoped tools."""

import os
import subprocess
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

APP_NAME = "CyberTermux AI"
HOST = "127.0.0.1"
PORT = int(os.environ.get("CYBERTERMUX_PORT", "8765"))
MAX_READ_BYTES = 256 * 1024
MAX_WRITE_BYTES = 256 * 1024
CONFIRM_WRITE = "I_APPROVE_THIS_FILE_WRITE"

WORKSPACE = Path(
    os.environ.get("CYBERTERMUX_WORKSPACE", str(Path.home() / "CyberTermux-Workspace"))
).expanduser().resolve()
WORKSPACE.mkdir(parents=True, exist_ok=True)

mcp = FastMCP(APP_NAME, host=HOST, port=PORT)


def safe_path(relative_path: str) -> Path:
    candidate = Path(relative_path)
    if candidate.is_absolute():
        raise ValueError("Use a relative path inside the workspace.")
    resolved = (WORKSPACE / candidate).resolve()
    try:
        resolved.relative_to(WORKSPACE)
    except ValueError as exc:
        raise ValueError("Path is outside the allowed workspace.") from exc
    return resolved


def find_git_root(relative_path: str) -> Path:
    target = safe_path(relative_path or ".")
    if not target.exists():
        raise FileNotFoundError("Directory does not exist.")
    result = subprocess.run(
        ["git", "-C", str(target), "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, timeout=10, check=False
    )
    if result.returncode:
        raise ValueError("Selected path is not inside a Git repository.")
    root = Path(result.stdout.strip()).resolve()
    try:
        root.relative_to(WORKSPACE)
    except ValueError as exc:
        raise ValueError("Git repository is outside the workspace.") from exc
    return root


@mcp.tool()
def workspace_info() -> dict[str, Any]:
    """Show workspace location and server safety limits."""
    return {
        "workspace": str(WORKSPACE),
        "host": HOST,
        "port": PORT,
        "max_read_bytes": MAX_READ_BYTES,
        "max_write_bytes": MAX_WRITE_BYTES,
        "arbitrary_shell_enabled": False,
    }


@mcp.tool()
def list_files(relative_path: str = ".", max_entries: int = 200) -> dict[str, Any]:
    """List non-hidden files and directories in the workspace."""
    if not 1 <= max_entries <= 200:
        raise ValueError("max_entries must be from 1 to 200.")
    folder = safe_path(relative_path)
    if not folder.is_dir():
        raise NotADirectoryError("Directory does not exist.")
    entries = []
    for item in sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if item.name.startswith("."):
            continue
        try:
            item.resolve().relative_to(WORKSPACE)
        except ValueError:
            continue
        entries.append({
            "name": item.name,
            "type": "directory" if item.is_dir() else "file",
            "size_bytes": item.stat().st_size if item.is_file() else None,
        })
        if len(entries) >= max_entries:
            break
    return {"path": relative_path, "entries": entries, "count": len(entries)}


@mcp.tool()
def read_text_file(relative_path: str) -> dict[str, str]:
    """Read a UTF-8 text file inside the workspace, up to 256 KiB."""
    path = safe_path(relative_path)
    if not path.is_file():
        raise FileNotFoundError("File does not exist.")
    if path.stat().st_size > MAX_READ_BYTES:
        raise ValueError("File exceeds the 256 KiB read limit.")
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("File is not valid UTF-8 text.") from exc
    return {"path": relative_path, "content": content}


@mcp.tool()
def write_text_file(relative_path: str, content: str, confirmation: str) -> dict[str, Any]:
    """Create or replace a UTF-8 file after exact user confirmation."""
    if confirmation != CONFIRM_WRITE:
        raise PermissionError(f"Write blocked. Exact confirmation required: {CONFIRM_WRITE}")
    if len(content.encode("utf-8")) > MAX_WRITE_BYTES:
        raise ValueError("Content exceeds the 256 KiB write limit.")
    path = safe_path(relative_path)
    if path.exists() and path.is_dir():
        raise IsADirectoryError("Target is a directory.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path = safe_path(relative_path)
    path.write_text(content, encoding="utf-8")
    return {"ok": True, "path": relative_path, "bytes_written": path.stat().st_size}


@mcp.tool()
def git_status(relative_path: str = ".") -> dict[str, str]:
    """Read Git status for a repository inside the workspace."""
    root = find_git_root(relative_path)
    result = subprocess.run(
        ["git", "-C", str(root), "status", "--short", "--branch"],
        capture_output=True, text=True, timeout=10, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git status failed.")
    return {"repository": str(root.relative_to(WORKSPACE)), "status": result.stdout}


@mcp.tool()
def git_log(relative_path: str = ".", limit: int = 10) -> dict[str, str]:
    """Read recent commit summaries without changing the repository."""
    if not 1 <= limit <= 30:
        raise ValueError("limit must be from 1 to 30.")
    root = find_git_root(relative_path)
    result = subprocess.run(
        ["git", "-C", str(root), "log", f"-{limit}", "--oneline", "--decorate"],
        capture_output=True, text=True, timeout=10, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git log failed.")
    return {"repository": str(root.relative_to(WORKSPACE)), "commits": result.stdout}


if __name__ == "__main__":
    print(f"{APP_NAME} starting at http://{HOST}:{PORT}/mcp")
    print(f"Workspace: {WORKSPACE}")
    print("Loopback-only server. No arbitrary shell execution.")
    mcp.run(transport="streamable-http")
