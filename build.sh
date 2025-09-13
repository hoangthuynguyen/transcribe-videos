#!/bin/bash

# Build script for Render deployment
echo "Starting build process..."

# Install system dependencies
echo "Installing system dependencies..."
apt-get update
apt-get install -y ffmpeg git

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --no-cache-dir -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p uploads outputs

# Set permissions
echo "Setting permissions..."
chmod 755 uploads outputs

echo "Build completed successfully!"
