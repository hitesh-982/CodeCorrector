#!/bin/bash

# Frontend setup script

set -e

echo "🎨 Code Corrector - Frontend Setup"
echo "==================================="
echo ""

# Determine script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
FRONTEND_DIR="${PROJECT_ROOT}/frontend"

cd "$FRONTEND_DIR"

echo "📁 Working directory: $FRONTEND_DIR"
echo ""

# Check Node.js version
echo "📦 Checking Node.js version..."
if ! command -v node &> /dev/null; then
    echo "  ❌ Node.js not found!"
    echo ""
    echo "Please install Node.js 18+ from:"
    echo "  https://nodejs.org/"
    echo ""
    echo "Or use Homebrew:"
    echo "  brew install node"
    exit 1
fi

NODE_VERSION=$(node --version)
echo "  Node.js version: $NODE_VERSION"

if ! command -v npm &> /dev/null; then
    echo "  ❌ npm not found!"
    exit 1
fi

NPM_VERSION=$(npm --version)
echo "  npm version: $NPM_VERSION"

echo ""

# Install dependencies
if [ ! -d "node_modules" ]; then
    echo "📚 Installing dependencies..."
    npm install
    echo "  ✓ Dependencies installed"
else
    echo "✓ Dependencies already installed"
    echo ""
    read -p "Do you want to reinstall dependencies? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "📚 Reinstalling dependencies..."
        npm install
        echo "  ✓ Dependencies reinstalled"
    fi
fi

echo ""
echo "=" * 50
echo "✅ Frontend setup complete!"
echo ""
echo "To start the development server:"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo "The app will be available at:"
echo "  http://localhost:5173"
echo ""
