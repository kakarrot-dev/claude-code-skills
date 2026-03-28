#!/bin/bash

echo "🔧 Setting up Video Knowledge Extractor..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Validate Python version (require 3.8+)
required_version="3.8"
if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)" 2>/dev/null; then
    echo "❌ Error: Python 3.8 or higher is required. Found version $python_version"
    exit 1
fi
echo "✓ Python version check passed"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
if ! pip3 install -r requirements.txt; then
    echo "❌ Error: Failed to install Python dependencies"
    exit 1
fi
echo "✓ Python dependencies installed successfully"

# Check ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  ffmpeg not found. Installing..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # Check if Homebrew is installed
        if ! command -v brew &> /dev/null; then
            echo "❌ Error: Homebrew is not installed. Please install Homebrew first:"
            echo "  /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            exit 1
        fi
        if ! brew install ffmpeg; then
            echo "❌ Error: Failed to install ffmpeg via Homebrew"
            exit 1
        fi
    else
        echo "❌ Error: ffmpeg is required but not installed. Please install ffmpeg manually"
        exit 1
    fi
fi
echo "✓ ffmpeg is available"

# Create logs directory
mkdir -p logs

# Download Whisper base model
echo "📥 Downloading Whisper base model..."
if ! python3 -c "import whisper; whisper.load_model('base')"; then
    echo "❌ Error: Failed to download Whisper base model"
    exit 1
fi
echo "✓ Whisper base model downloaded successfully"

echo "✅ Setup complete!"
