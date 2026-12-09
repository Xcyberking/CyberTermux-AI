#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  echo "Virtual environment missing. Run: bash termux_setup.sh"
  exit 1
fi
mkdir -p "$HOME/CyberTermux-Workspace"
. .venv/bin/activate
export CYBERTERMUX_WORKSPACE="${CYBERTERMUX_WORKSPACE:-$HOME/CyberTermux-Workspace}"
exec python mcp_server.py
