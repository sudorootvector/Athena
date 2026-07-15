#!/usr/bin/env bash
set -euo pipefail

JARVIS_DIR="${JARVIS_DIR:-$HOME/jarvis}"
PYTHON="${PYTHON:-python3}"
VENV_DIR="${JARVIS_DIR}/venv"

echo "========================================"
echo "  JARVIS - AI Assistant for Arch Linux"
echo "========================================"
echo ""

# Check Python version
echo "[*] Checking Python version..."
PYTHON_VERSION=$($PYTHON --version 2>&1 | grep -oP '\d+\.\d+' | head -1)
if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" 2>/dev/null; then
    echo "  Python $PYTHON_VERSION detected"
else
    echo "  Error: Python 3.10+ required. Found: $PYTHON_VERSION"
    exit 1
fi

# Install system dependencies
echo "[*] Installing system dependencies..."
if command -v pacman &> /dev/null; then
    sudo pacman -S --needed --noconfirm \
        python python-pip \
        portaudio \
        alsa-utils alsa-lib \
        pulseaudio pulseaudio-alsa \
        xdg-utils \
        ffmpeg \
        wget curl \
        base-devel 2>/dev/null || true
elif command -v apt-get &> /dev/null; then
    sudo apt-get update
    sudo apt-get install -y \
        python3 python3-pip python3-venv \
        portaudio19-dev \
        pulseaudio \
        xdg-utils \
        ffmpeg \
        wget curl \
        build-essential 2>/dev/null || true
fi

# Create project directory
echo "[*] Setting up project directory..."
mkdir -p "$JARVIS_DIR/data"
mkdir -p "$JARVIS_DIR/logs"
mkdir -p "$JARVIS_DIR/assets"
mkdir -p "$HOME/.config/jarvis"

# Create virtual environment
echo "[*] Creating Python virtual environment..."
if [ ! -d "$VENV_DIR" ]; then
    $PYTHON -m venv "$VENV_DIR"
fi

# Install Python dependencies
echo "[*] Installing Python dependencies..."
source "$VENV_DIR/bin/activate"
pip install --upgrade pip wheel setuptools
pip install -r "$JARVIS_DIR/requirements.txt"

# Setup configuration
echo "[*] Setting up configuration..."
if [ ! -f "$JARVIS_DIR/.env" ]; then
    cp "$JARVIS_DIR/.env.example" "$JARVIS_DIR/.env"
    echo "  Created .env file - please edit with your API keys"
fi

# Create desktop entry
echo "[*] Creating desktop entry..."
DESKTOP_FILE="$HOME/.local/share/applications/jarvis.desktop"
mkdir -p "$HOME/.local/share/applications"
cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Name=JARVIS AI
Comment=Lightweight AI Assistant for Arch Linux
Exec=$VENV_DIR/bin/python $JARVIS_DIR/main.py
Icon=$JARVIS_DIR/assets/icon.png
Terminal=true
Type=Application
Categories=Utility;AI;
EOF

# Create launcher shell script
cat > "$JARVIS_DIR/jarvis.sh" << 'SCRIPT'
#!/usr/bin/env bash
DIR="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$DIR"
source "$DIR/venv/bin/activate"
python "$DIR/main.py"
SCRIPT
chmod +x "$JARVIS_DIR/jarvis.sh"

# Add alias to .bashrc
if ! grep -q "alias jarvis=" "$HOME/.bashrc" 2>/dev/null; then
    echo "alias jarvis='cd $JARVIS_DIR && PYTHONPATH=$JARVIS_DIR $VENV_DIR/bin/python $JARVIS_DIR/main.py'" >> "$HOME/.bashrc"
    echo "  Added 'jarvis' alias to .bashrc"
fi

# Create systemd user service
echo "[*] Creating systemd user service..."
SERVICE_DIR="$HOME/.config/systemd/user"
mkdir -p "$SERVICE_DIR"
cat > "$SERVICE_DIR/jarvis.service" << EOF
[Unit]
Description=JARVIS AI Assistant
After=network.target sound.target

[Service]
Type=simple
ExecStart=$VENV_DIR/bin/python $JARVIS_DIR/main.py
WorkingDirectory=$JARVIS_DIR
Environment=PATH=$VENV_DIR/bin:/usr/local/bin:/usr/bin:/bin
Environment=PYTHONUNBUFFERED=1
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
EOF

"

echo ""
echo "========================================"
echo "  Installation Complete!"
echo "========================================"
echo ""
echo "  Next steps:"
echo "  1. Edit $JARVIS_DIR/.env with your API keys"
echo "  2. Run: source ~/.bashrc"
echo "  3. Run: jarvis"
echo ""
echo "  Or: $JARVIS_DIR/jarvis.sh"
echo ""
echo "  For Google integration (Gmail/Calendar):"
echo "  - Run: jarvis"
echo "  - Type: /auth google"
echo ""
echo "  To change AI model:"
echo "  - Type: /model llama-3.3-70b-versatile"
echo "  - Available: llama-3.1-8b-instant, mixtral-8x7b-32768, llama-3.3-70b-versatile"
echo ""
echo "  Available modes:"
echo "  - /mode text    - Text input only"
echo "  - /mode voice  - Always-listening voice mode"
echo "  - /mode wake   - Wake word activated"
echo "========================================"
