#!/bin/bash

# Backend setup script for Mac M4

set -e

echo "🔧 Code Corrector - Backend Setup"
echo "=================================="
echo ""

# Determine script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="${PROJECT_ROOT}/backend"

cd "$BACKEND_DIR"

echo "📁 Working directory: $BACKEND_DIR"
echo ""

# Check Python version
echo "🐍 Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "  Python version: $PYTHON_VERSION"

# Check if version is 3.10 or higher
REQUIRED_VERSION="3.10"
if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo "  ❌ Python 3.10+ required"
    exit 1
fi

echo ""

# Create virtual environment
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
    echo "  ✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source .venv/bin/activate

echo ""

# Upgrade pip
echo "⬆️  Upgrading pip, setuptools, and wheel..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
echo "  ✓ Build tools upgraded"

echo ""

# Install llama-cpp-python with Metal support
echo "🚀 Installing llama-cpp-python with Metal acceleration..."
echo "  This may take a few minutes..."

# Set environment variables for Metal support on M4
export CMAKE_ARGS="-DLLAMA_METAL=on"
export FORCE_CMAKE=1

pip install llama-cpp-python --no-cache-dir > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo "  ✓ llama-cpp-python installed with Metal support"
else
    echo "  ⚠️  Installation completed with warnings (this is usually OK)"
fi

echo ""

# Install other requirements
echo "📚 Installing other dependencies..."
pip install -r requirements.txt > /dev/null 2>&1

echo "  ✓ All dependencies installed"

echo ""

# Check if model exists
MODEL_DIR="${PROJECT_ROOT}/models"
MODEL_FILE="${MODEL_DIR}/deepseek-coder-1.3b-instruct.Q4_K_M.gguf"

if [ -f "$MODEL_FILE" ]; then
    echo "✓ Model found: $MODEL_FILE"
    echo "  Size: $(du -h "$MODEL_FILE" | cut -f1)"
else
    echo "⚠️  Model not found!"
    echo ""
    echo "📥 To download the model, run:"
    echo "  bash scripts/download_model.sh"
    echo ""
    echo "Or to quantize from HuggingFace:"
    echo "  python scripts/quantize_model.py"
fi

echo ""
echo "=" * 50
echo "✅ Backend setup complete!"
echo ""
echo "To start the backend server:"
echo "  cd backend"
echo "  source .venv/bin/activate"
echo "  python main.py"
echo ""
echo "Or use uvicorn directly:"
echo "  uvicorn main:app --reload"
echo ""
