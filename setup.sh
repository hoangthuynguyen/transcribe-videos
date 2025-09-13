#!/bin/bash

# Video Transcription Service - Setup Script
echo "🚀 Setting up Video Transcription Service..."

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads outputs static/css static/js templates

# Set permissions
echo "🔐 Setting permissions..."
chmod 755 uploads outputs
chmod +x build.sh test_api.py

# Check if Python is installed
echo "🐍 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+ first."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python version: $python_version"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if FFmpeg is installed
echo "🎬 Checking FFmpeg installation..."
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpeg is not installed. Please install FFmpeg:"
    echo "   macOS: brew install ffmpeg"
    echo "   Ubuntu: sudo apt install ffmpeg"
    echo "   Windows: Download from https://ffmpeg.org/"
else
    echo "✅ FFmpeg is installed"
fi

# Create a simple test video (if ffmpeg is available)
if command -v ffmpeg &> /dev/null; then
    echo "🎥 Creating test video..."
    ffmpeg -f lavfi -i testsrc=duration=10:size=320x240:rate=1 -f lavfi -i sine=frequency=1000:duration=10 -c:v libx264 -c:a aac -shortest test_video.mp4 -y 2>/dev/null
    if [ -f "test_video.mp4" ]; then
        echo "✅ Test video created: test_video.mp4"
    else
        echo "⚠️  Could not create test video"
    fi
fi

echo ""
echo "🎉 Setup completed!"
echo ""
echo "📋 Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Run the service: python main.py"
echo "3. Open browser: http://localhost:8000"
echo "4. Test the API: python test_api.py"
echo ""
echo "📖 For deployment instructions, see DEPLOYMENT.md"
echo "📚 For full documentation, see README.md"
