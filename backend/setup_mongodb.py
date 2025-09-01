#!/usr/bin/env python3
"""
MongoDB Setup Script for Resume AI Assistant
This script helps you set up MongoDB for the application.
"""

import subprocess
import sys
import os
from pathlib import Path

def check_mongodb_installed():
    """Check if MongoDB is installed on the system"""
    try:
        result = subprocess.run(['mongod', '--version'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def install_mongodb_ubuntu():
    """Install MongoDB on Ubuntu/Debian systems"""
    print("🔧 Installing MongoDB on Ubuntu/Debian...")
    
    commands = [
        "sudo apt-get update",
        "sudo apt-get install -y gnupg curl",
        "curl -fsSL https://pgp.mongodb.com/server-7.0.asc | sudo gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor",
        "echo 'deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse' | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list",
        "sudo apt-get update",
        "sudo apt-get install -y mongodb-org",
        "sudo systemctl start mongod",
        "sudo systemctl enable mongod"
    ]
    
    for cmd in commands:
        print(f"Running: {cmd}")
        result = subprocess.run(cmd, shell=True)
        if result.returncode != 0:
            print(f"❌ Failed to run: {cmd}")
            return False
    
    print("✅ MongoDB installed successfully!")
    return True

def install_mongodb_macos():
    """Install MongoDB on macOS using Homebrew"""
    print("🔧 Installing MongoDB on macOS...")
    
    commands = [
        "brew tap mongodb/brew",
        "brew install mongodb-community",
        "brew services start mongodb/brew/mongodb-community"
    ]
    
    for cmd in commands:
        print(f"Running: {cmd}")
        result = subprocess.run(cmd, shell=True)
        if result.returncode != 0:
            print(f"❌ Failed to run: {cmd}")
            return False
    
    print("✅ MongoDB installed successfully!")
    return True

def install_mongodb_windows():
    """Provide instructions for Windows MongoDB installation"""
    print("🔧 MongoDB installation on Windows:")
    print("1. Download MongoDB Community Server from: https://www.mongodb.com/try/download/community")
    print("2. Run the installer and follow the setup wizard")
    print("3. Make sure to install MongoDB as a service")
    print("4. Add MongoDB bin directory to your PATH")
    print("5. Start MongoDB service")
    return True

def test_mongodb_connection():
    """Test MongoDB connection"""
    try:
        import pymongo
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        client.admin.command('ping')
        print("✅ MongoDB connection successful!")
        return True
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False

def create_env_file():
    """Create or update .env file with MongoDB configuration"""
    env_path = Path("../.env")
    
    if env_path.exists():
        # Read existing .env file
        with open(env_path, 'r') as f:
            content = f.read()
        
        # Check if MongoDB config already exists
        if "MONGODB_URI" not in content:
            with open(env_path, 'a') as f:
                f.write("\n# MongoDB Configuration\n")
                f.write("MONGODB_URI=mongodb://localhost:27017\n")
                f.write("MONGODB_DB=resume_ai_assistant\n")
            print("✅ Added MongoDB configuration to .env file")
        else:
            print("✅ MongoDB configuration already exists in .env file")
    else:
        # Create new .env file
        with open(env_path, 'w') as f:
            f.write("# OpenAI Configuration\n")
            f.write("OPENAI_API_KEY=your_openai_api_key_here\n\n")
            f.write("# MongoDB Configuration\n")
            f.write("MONGODB_URI=mongodb://localhost:27017\n")
            f.write("MONGODB_DB=resume_ai_assistant\n")
        print("✅ Created .env file with MongoDB configuration")

def main():
    """Main setup function"""
    print("🚀 MongoDB Setup for Resume AI Assistant")
    print("=" * 50)
    
    # Check if MongoDB is already installed
    if check_mongodb_installed():
        print("✅ MongoDB is already installed!")
    else:
        print("❌ MongoDB is not installed.")
        
        # Detect operating system
        if sys.platform.startswith('linux'):
            if os.path.exists('/etc/debian_version'):
                install_mongodb_ubuntu()
            else:
                print("⚠️ Please install MongoDB manually for your Linux distribution")
        elif sys.platform == 'darwin':  # macOS
            install_mongodb_macos()
        elif sys.platform.startswith('win'):
            install_mongodb_windows()
        else:
            print("⚠️ Unsupported operating system. Please install MongoDB manually.")
    
    # Test connection
    if test_mongodb_connection():
        # Create/update .env file
        create_env_file()
        
        print("\n🎉 MongoDB setup completed successfully!")
        print("\nNext steps:")
        print("1. Make sure MongoDB is running")
        print("2. Update your .env file with your OpenAI API key")
        print("3. Install Python dependencies: pip install -r requirements.txt")
        print("4. Start the application: uvicorn main:app --reload")
    else:
        print("\n❌ MongoDB setup failed. Please check the installation.")
        print("Make sure MongoDB is running and accessible at mongodb://localhost:27017")

if __name__ == "__main__":
    main() 