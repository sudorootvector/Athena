#!/usr/bin/env bash
# Quick setup script - runs install.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
export JARVIS_DIR="$SCRIPT_DIR"

echo "JARVIS Quick Setup"
echo "=================="
echo ""

# Make install.sh executable and run it
chmod +x "$SCRIPT_DIR/install.sh"
"$SCRIPT_DIR/install.sh"
