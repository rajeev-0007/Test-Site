#!/usr/bin/env python3
"""
Test script to verify the Discord bot structure and imports.
This script tests the bot without actually connecting to Discord.
"""

import sys
import os
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """Test if all modules can be imported without errors."""
    print("🔍 Testing imports...")
    
    try:
        from src.utils.logger import setup_logger, get_logger
        print("✅ Logger utils imported successfully")
    except Exception as e:
        print(f"❌ Failed to import logger utils: {e}")
        return False
    
    try:
        from src.utils.error_handler import ErrorHandler
        print("✅ Error handler imported successfully")
    except Exception as e:
        print(f"❌ Failed to import error handler: {e}")
        return False
    
    # Test logger functionality
    try:
        logger = setup_logger("TestLogger", "INFO")
        logger.info("Test log message")
        print("✅ Logger functionality working")
    except Exception as e:
        print(f"❌ Logger functionality failed: {e}")
        return False
    
    return True

def test_project_structure():
    """Test if the project structure is correct."""
    print("\n📁 Testing project structure...")
    
    required_files = [
        "main.py",
        "requirements.txt",
        ".env.example",
        "README.md",
        "src/__init__.py",
        "src/bot/__init__.py",
        "src/bot/bot.py",
        "src/cogs/__init__.py",
        "src/cogs/help.py",
        "src/cogs/music.py",
        "src/utils/__init__.py",
        "src/utils/logger.py",
        "src/utils/error_handler.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    
    print("✅ All required files present")
    return True

def test_configuration():
    """Test configuration setup."""
    print("\n⚙️ Testing configuration...")
    
    # Check if .env.example exists
    if not os.path.exists(".env.example"):
        print("❌ .env.example file missing")
        return False
    
    # Check environment variable template
    with open(".env.example", "r") as f:
        content = f.read()
        required_vars = ["DISCORD_BOT_TOKEN", "COMMAND_PREFIX", "LOG_LEVEL"]
        
        for var in required_vars:
            if var not in content:
                print(f"❌ Missing environment variable: {var}")
                return False
    
    print("✅ Configuration template is valid")
    return True

def main():
    """Run all tests."""
    print("🎵 Discord Music Bot Structure Test")
    print("===================================")
    
    tests = [
        test_project_structure,
        test_configuration,
        test_imports
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The bot structure is ready.")
        print("\n📝 Next steps:")
        print("1. Copy .env.example to .env")
        print("2. Add your Discord bot token to .env")
        print("3. Install dependencies: pip install -r requirements.txt")
        print("4. Run the bot: python main.py")
        return True
    else:
        print("❌ Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)