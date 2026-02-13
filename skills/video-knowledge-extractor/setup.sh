#!/bin/bash

echo "🔧 Setting up Video Knowledge Extractor..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

# Check ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  ffmpeg not found. Installing..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install ffmpeg
    else
        echo "Please install ffmpeg manually"
        exit 1
    fi
fi

# Create logs directory
mkdir -p logs

# Download Whisper base model
echo "📥 Downloading Whisper base model..."
python3 -c "import whisper; whisper.load_model('base')"

echo "✅ Setup complete!"
