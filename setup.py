#!/usr/bin/env python3
"""
Setup script for Audio-to-Text Searchable Transcript Tool
"""

import os
import sys
import subprocess
import shutil

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['uploads', 'transcripts', 'static/css', 'static/js', 'templates']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✅ Directories created")

def install_dependencies():
    """Install Python dependencies"""
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        return False
    return True

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write("""# Environment variables for Audio-to-Text Transcript Tool

# Flask settings
SECRET_KEY=dev-secret-key-change-in-production
FLASK_DEBUG=True

# Google Cloud Speech-to-Text API
# Set this to the path of your Google Cloud service account credentials JSON file
GOOGLE_APPLICATION_CREDENTIALS=path/to/your/credentials.json

# Optional: Database settings
# DATABASE_URL=sqlite:///transcripts.db
""")
        print("✅ .env file created (please update with your credentials)")
    else:
        print("ℹ️  .env file already exists")

def check_ffmpeg():
    """Check if ffmpeg is installed (required for pydub)"""
    if shutil.which('ffmpeg') is None:
        print("⚠️  ffmpeg not found. Please install ffmpeg:")
        print("   - macOS: brew install ffmpeg")
        print("   - Ubuntu/Debian: sudo apt-get install ffmpeg")
        print("   - Windows: Download from https://ffmpeg.org/download.html")
        return False
    print("✅ ffmpeg found")
    return True

def main():
    """Main setup function"""
    print("🚀 Setting up Audio-to-Text Searchable Transcript Tool")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed during dependency installation")
        sys.exit(1)
    
    # Check ffmpeg
    check_ffmpeg()
    
    # Create .env file
    create_env_file()
    
    print("\n" + "=" * 60)
    print("✅ Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Set up Google Cloud Speech-to-Text API:")
    print("   - Create a Google Cloud project")
    print("   - Enable Speech-to-Text API")
    print("   - Create a service account and download credentials.json")
    print("   - Update GOOGLE_APPLICATION_CREDENTIALS in .env file")
    print("\n2. Run the application:")
    print("   python app.py")
    print("\n3. Open your browser and go to: http://localhost:5000")
    print("\n📚 For more information, see the README.md file")

if __name__ == "__main__":
    main() 