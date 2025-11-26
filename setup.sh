#!/bin/bash

# Discord Music Bot Setup Script
# This script helps set up the Discord music bot environment

echo "🎵 Discord Music Bot Setup Script"
echo "=================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python $required_version or higher is required. Found: $python_version"
    exit 1
fi

echo "✅ Python $python_version detected"

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpeg is not installed. Music playback requires FFmpeg."
    echo "   Please install FFmpeg:"
    echo "   - Ubuntu/Debian: sudo apt update && sudo apt install ffmpeg"
    echo "   - macOS: brew install ffmpeg"
    echo "   - Windows: Download from https://ffmpeg.org/download.html"
    echo ""
    read -p "Continue without FFmpeg? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✅ FFmpeg detected"
fi

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created. Please edit it with your Discord bot token."
    echo ""
    echo "📝 Setup Instructions:"
    echo "1. Create a Discord bot at https://discord.com/developers/applications"
    echo "2. Enable the following intents:"
    echo "   - Message Content Intent"
    echo "   - Server Members Intent"
    echo "   - Voice States Intent"
    echo "3. Copy your bot token and add it to the .env file"
    echo "4. Invite the bot to your server with these permissions:"
    echo "   - Read Messages/View Channels"
    echo "   - Send Messages"
    echo "   - Connect"
    echo "   - Speak"
    echo "   - Use External Emojis"
    echo ""
    echo "🔑 Edit the .env file and add your Discord bot token to DISCORD_BOT_TOKEN"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "🚀 To run the bot:"
echo "   source venv/bin/activate"
echo "   python main.py"
echo ""
echo "📚 For more information, see README.md"