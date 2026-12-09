#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

cd "$(dirname "$0")"
pkg update -y
pkg install -y python git
python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
mkdir -p "$HOME/CyberTermux-Workspace"

cat <<'EOF'
CyberTermux AI setup completed.

To start the local MCP server:
  cd CyberTermux-AI
  source .venv/bin/activate
  export CYBERTERMUX_WORKSPACE="$HOME/CyberTermux-Workspace"
  python mcp_server.py

The server is local-only at 127.0.0.1:8765/mcp.
Do not expose it to the public internet without a reviewed authentication setup.
EOF
