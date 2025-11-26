#!/usr/bin/env python3
"""
Test script to verify the music bot structure
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported"""
    try:
        print("Testing imports...")
        
        # Test config
        from config import Config
        print("✓ Config imported successfully")
        
        # Test utils
        from utils.audio_player import AudioPlayer, AudioEffects
        print("✓ AudioPlayer and AudioEffects imported successfully")
        
        from utils.queue_manager import QueueManager, Track
        print("✓ QueueManager and Track imported successfully")
        
        from utils.music_source_resolver import MusicSourceResolver
        print("✓ MusicSourceResolver imported successfully")
        
        # Test main bot structure
        import discord
        from discord.ext import commands
        print("✓ Discord.py imported successfully")
        
        print("\n✅ All imports successful! The bot structure is correct.")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_config():
    """Test configuration"""
    try:
        from config import Config
        
        print("\nTesting configuration...")
        
        # Check if required config exists
        if hasattr(Config, 'DISCORD_TOKEN'):
            print("✓ DISCORD_TOKEN configuration found")
        else:
            print("❌ DISCORD_TOKEN configuration missing")
        
        if hasattr(Config, 'FFMPEG_OPTIONS'):
            print("✓ FFMPEG_OPTIONS configuration found")
        else:
            print("❌ FFMPEG_OPTIONS configuration missing")
        
        if hasattr(Config, 'YTDLP_FORMAT_OPTIONS'):
            print("✓ YTDLP_FORMAT_OPTIONS configuration found")
        else:
            print("❌ YTDLP_FORMAT_OPTIONS configuration missing")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test error: {e}")
        return False

def main():
    """Main test function"""
    print("🎵 Discord Music Bot - Structure Test")
    print("=" * 50)
    
    success = True
    
    # Test imports
    if not test_imports():
        success = False
    
    # Test configuration
    if not test_config():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 All tests passed! The bot is ready to run.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Install FFmpeg on your system")
        print("3. Copy .env.example to .env and fill in your credentials")
        print("4. Run the bot: python run.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()