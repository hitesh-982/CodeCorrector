#!/bin/bash

# Script to download pre-quantized DeepSeek Coder 1.3B GGUF model

set -e

echo "🔧 Code Corrector - Model Download Script"
echo "=========================================="
echo ""

# Model details
MODEL_NAME="deepseek-coder-1.3b-instruct"
QUANT_TYPE="Q4_K_M"
MODEL_FILE="${MODEL_NAME}.${QUANT_TYPE}.gguf"

# Determine script directory and model directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
MODEL_DIR="${PROJECT_ROOT}/models"

# Create models directory if it doesn't exist
mkdir -p "$MODEL_DIR"

echo "📁 Model directory: $MODEL_DIR"
echo "📦 Model file: $MODEL_FILE"
echo ""

# Check if model already exists
if [ -f "${MODEL_DIR}/${MODEL_FILE}" ]; then
    echo "✓ Model already exists at ${MODEL_DIR}/${MODEL_FILE}"
    echo "  Size: $(du -h "${MODEL_DIR}/${MODEL_FILE}" | cut -f1)"
    echo ""
    read -p "Do you want to re-download? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Skipping download."
        exit 0
    fi
fi

echo "🌐 Downloading pre-quantized GGUF model..."
echo ""

# Try to download from HuggingFace
# Note: Update this URL with the actual pre-quantized model URL when available
HF_REPO="TheBloke/deepseek-coder-1.3b-instruct-GGUF"
HF_FILE="deepseek-coder-1.3b-instruct.Q4_K_M.gguf"

echo "Attempting to download from HuggingFace..."
echo "Repository: $HF_REPO"
echo "File: $HF_FILE"
echo ""

# Check if huggingface-cli is available
if command -v huggingface-cli &> /dev/null; then
    echo "Using huggingface-cli..."
    huggingface-cli download "$HF_REPO" "$HF_FILE" --local-dir "$MODEL_DIR" --local-dir-use-symlinks False
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✓ Download complete!"
        echo "  Model saved to: ${MODEL_DIR}/${HF_FILE}"
        echo "  Size: $(du -h "${MODEL_DIR}/${HF_FILE}" | cut -f1)"
        exit 0
    fi
fi

# Fallback: Try wget
echo "Trying wget..."
DOWNLOAD_URL="https://huggingface.co/${HF_REPO}/resolve/main/${HF_FILE}"

if command -v wget &> /dev/null; then
    wget -O "${MODEL_DIR}/${MODEL_FILE}" "$DOWNLOAD_URL"
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✓ Download complete!"
        echo "  Model saved to: ${MODEL_DIR}/${MODEL_FILE}"
        echo "  Size: $(du -h "${MODEL_DIR}/${MODEL_FILE}" | cut -f1)"
        exit 0
    fi
fi

# Fallback: Try curl
echo "Trying curl..."
if command -v curl &> /dev/null; then
    curl -L -o "${MODEL_DIR}/${MODEL_FILE}" "$DOWNLOAD_URL"
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✓ Download complete!"
        echo "  Model saved to: ${MODEL_DIR}/${MODEL_FILE}"
        echo "  Size: $(du -h "${MODEL_DIR}/${MODEL_FILE}" | cut -f1)"
        exit 0
    fi
fi

# If all methods failed, provide manual instructions
echo ""
echo "❌ Automatic download failed."
echo ""
echo "📋 Manual Download Instructions:"
echo "================================"
echo ""
echo "1. Visit: https://huggingface.co/${HF_REPO}"
echo "2. Download the file: ${HF_FILE}"
echo "3. Save it to: ${MODEL_DIR}/"
echo ""
echo "Alternative: Use the quantization script to convert from HuggingFace model:"
echo "  python scripts/quantize_model.py"
echo ""

exit 1
