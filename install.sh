#!/bin/bash
#
# DeepSeek Code - One-Line Installer
# https://github.com/yksanjo/deepseek-code
#
# Usage: curl -fsSL https://raw.githubusercontent.com/yksanjo/deepseek-code/main/install.sh | bash
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
REPO_URL="https://github.com/yksanjo/deepseek-code.git"
INSTALL_DIR="${HOME}/.local/share/deepseek-code"
PYTHON_MIN_VERSION="3.10"

echo -e "${BLUE}"
echo "  ____                 ____            _"
echo " |  _ \\  ___  ___ _ __/ ___|  ___  ___| | __"
echo " | | | |/ _ \\/ _ \\ '_ \\___ \\ / _ \\/ _ \\ |/ /"
echo " | |_| |  __/  __/ |_) |__) |  __/  __/   <"
echo " |____/ \\___|\\___| .__/____/ \\___|\\___|_|\\_\\"
echo "   ____          |_|  _"
echo "  / ___|___   __| | ___"
echo " | |   / _ \\ / _\` |/ _ \\"
echo " | |__| (_) | (_| |  __/"
echo "  \\____\\___/ \\__,_|\\___|"
echo ""
echo -e "${NC}"
echo "🚀 DeepSeek Code Installer"
echo ""

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Get Python version
get_python_version() {
    python3 --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+' | head -1
}

# Compare versions
version_ge() {
    printf '%s\n%s\n' "$2" "$1" | sort -V -C
}

echo -e "${BLUE}Checking prerequisites...${NC}"

# Check for Python
if command_exists python3; then
    PYTHON_VERSION=$(get_python_version)
    if version_ge "$PYTHON_VERSION" "$PYTHON_MIN_VERSION"; then
        echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"
        PYTHON_CMD="python3"
    else
        echo -e "${RED}✗ Python $PYTHON_VERSION found, but $PYTHON_MIN_VERSION+ required${NC}"
        echo "Please upgrade Python: https://www.python.org/downloads/"
        exit 1
    fi
else
    echo -e "${RED}✗ Python 3 not found${NC}"
    echo "Please install Python 3.10 or higher: https://www.python.org/downloads/"
    exit 1
fi

# Check for pip
if command_exists pip3 || $PYTHON_CMD -m pip --version >/dev/null 2>&1; then
    echo -e "${GREEN}✓ pip found${NC}"
    PIP_CMD="$PYTHON_CMD -m pip"
else
    echo -e "${YELLOW}⚠ pip not found, attempting to install...${NC}"
    curl -fsSL https://bootstrap.pypa.io/get-pip.py | $PYTHON_CMD
    PIP_CMD="$PYTHON_CMD -m pip"
fi

# Check for git
if command_exists git; then
    echo -e "${GREEN}✓ git found${NC}"
else
    echo -e "${RED}✗ git not found${NC}"
    echo "Please install git: https://git-scm.com/downloads"
    exit 1
fi

echo ""
echo -e "${BLUE}Installing DeepSeek Code...${NC}"

# Create install directory
mkdir -p "$INSTALL_DIR"

# Clone repository
echo "📦 Cloning repository..."
if [ -d "$INSTALL_DIR/.git" ]; then
    cd "$INSTALL_DIR"
    git pull origin main
else
    git clone "$REPO_URL" "$INSTALL_DIR"
    cd "$INSTALL_DIR"
fi

# Install package
echo "🔧 Installing package..."
$PIP_CMD install -e . --quiet

# Check installation
if command_exists deepseek-code; then
    echo -e "${GREEN}✓ Installation successful!${NC}"
else
    # Try to find the binary
    USER_BIN="$HOME/.local/bin"
    if [ -f "$USER_BIN/deepseek-code" ]; then
        echo -e "${YELLOW}⚠ deepseek-code installed to $USER_BIN but not in PATH${NC}"
        echo "Add the following to your shell profile:"
        echo "  export PATH=\"$USER_BIN:\$PATH\""
    else
        echo -e "${RED}✗ Installation may have failed${NC}"
        echo "Try installing manually:"
        echo "  pip install -e $INSTALL_DIR"
        exit 1
    fi
fi

echo ""
echo -e "${GREEN}🎉 DeepSeek Code installed successfully!${NC}"
echo ""

# Show version
deepseek-code version 2>/dev/null || true

echo ""
echo "📋 Next steps:"
echo ""
echo "1. Get your API key from https://platform.deepseek.com/"
echo "   (Add ~$5 in credits - that's months of usage!)"
echo ""
echo "2. Set your API key:"
echo "   export DEEPSEEK_API_KEY=your_key_here"
echo ""
echo "   Add this to your shell profile (~/.bashrc, ~/.zshrc, etc.) to make it permanent."
echo ""
echo "3. Start coding with AI:"
echo "   deepseek-code"
echo ""
echo "4. Or run a single task:"
echo "   deepseek-code run 'Fix the bug in main.py'"
echo ""

# Check if API key is set
if [ -z "$DEEPSEEK_API_KEY" ]; then
    echo -e "${YELLOW}⚠ DEEPSEEK_API_KEY not set yet${NC}"
else
    echo -e "${GREEN}✓ DEEPSEEK_API_KEY is already set${NC}"
fi

echo ""
echo "📚 Documentation: https://github.com/yksanjo/deepseek-code#readme"
echo "🐛 Report issues: https://github.com/yksanjo/deepseek-code/issues"
echo "⭐ Star the repo: https://github.com/yksanjo/deepseek-code"
echo ""
echo "Happy coding! 🚀"
