# CyberTermux AI

Phase 1: a localhost-only, workspace-scoped MCP server for Termux.

**Important:** ChatGPT cannot reach a phone's `127.0.0.1` directly. A future ChatGPT connection requires a reachable HTTPS MCP endpoint and authentication supported by the client. Do not expose this server publicly or use an unauthenticated tunnel.

## Install in Termux

```bash
pkg update -y
pkg install -y python git
git clone https://github.com/Xcyberking/CyberTermux-AI.git
cd CyberTermux-AI
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p ~/CyberTermux-Workspace
export CYBERTERMUX_WORKSPACE="$HOME/CyberTermux-Workspace"
python mcp_server.py
```

The MCP Streamable HTTP server listens on `127.0.0.1:8765/mcp`.

## Tools

- `workspace_info`: show workspace and safety limits.
- `list_files`: list workspace entries.
- `read_text_file`: read UTF-8 text files.
- `write_text_file`: write a file only with exact confirmation phrase `I_APPROVE_THIS_FILE_WRITE`.
- `git_status` and `git_log`: read-only Git inspection.

## Safety boundaries

- Loopback binding only; no LAN/public exposure.
- File paths are restricted to the configured workspace.
- File reads/writes are size-limited.
- No arbitrary shell execution, root access, or Android settings control.
- Never put passwords, tokens, private keys, or personal documents in the workspace.

## ChatGPT availability note

The current ChatGPT Help Center documents custom MCP server connections for Business and Enterprise/Edu workspaces on ChatGPT web, and says custom MCP connections are not available on mobile. This account is using the ChatGPT Free plan in the Android app, so the direct same-chat connection is not currently available here. Do not mistake a running local MCP server for a connected ChatGPT app. We can still build and test the Termux agent locally; direct ChatGPT use will require a supported ChatGPT workspace/client or a separate API-based client.

ChatGPT integration and authenticated remote access are a later phase. A local server by itself does not give this ChatGPT conversation access to Termux.
