#!/usr/bin/env python3
"""
Test script to verify the Audio-to-Text Transcript Tool setup
"""

import os
import sys
import sqlite3
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("🔄 Testing imports...")
    
    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        import pydub
        print("✅ Pydub imported successfully")
    except ImportError as e:
        print(f"❌ Pydub import failed: {e}")
        return False
    
    try:
        from flask_cors import CORS
        print("✅ Flask-CORS imported successfully")
    except ImportError as e:
        print(f"❌ Flask-CORS import failed: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv imported successfully")
    except ImportError as e:
        print(f"❌ python-dotenv import failed: {e}")
        return False
    
    return True

def test_directories():
    """Test if all required directories exist"""
    print("\n🔄 Testing directories...")
    
    required_dirs = ['uploads', 'transcripts', 'static', 'static/css', 'static/js', 'templates']
    
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✅ {directory}/ exists")
        else:
            print(f"❌ {directory}/ missing")
            return False
    
    return True

def test_files():
    """Test if all required files exist"""
    print("\n🔄 Testing files...")
    
    required_files = [
        'app.py',
        'config.py',
        'database.py',
        'speech_to_text.py',
        'requirements.txt',
        'templates/index.html',
        'static/css/style.css',
        'static/js/app.js'
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            return False
    
    return True

def test_database():
    """Test database initialization"""
    print("\n🔄 Testing database...")
    
    try:
        # Import our database module
        sys.path.append('.')
        from database import init_db, get_db_connection
        
        # Initialize database
        init_db()
        print("✅ Database initialized successfully")
        
        # Test connection
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='transcripts'")
        result = cursor.fetchone()
        conn.close()
        
        if result:
            print("✅ Transcripts table exists")
        else:
            print("❌ Transcripts table missing")
            return False
            
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False
    
    return True

def test_config():
    """Test configuration loading"""
    print("\n🔄 Testing configuration...")
    
    try:
        sys.path.append('.')
        from config import Config
        
        # Test basic config values
        assert hasattr(Config, 'UPLOAD_FOLDER')
        assert hasattr(Config, 'TRANSCRIPTS_FOLDER')
        assert hasattr(Config, 'ALLOWED_EXTENSIONS')
        
        print("✅ Configuration loaded successfully")
        print(f"   Upload folder: {Config.UPLOAD_FOLDER}")
        print(f"   Transcripts folder: {Config.TRANSCRIPTS_FOLDER}")
        print(f"   Allowed extensions: {', '.join(Config.ALLOWED_EXTENSIONS)}")
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False
    
    return True

def test_flask_app():
    """Test Flask app creation"""
    print("\n🔄 Testing Flask app...")
    
    try:
        sys.path.append('.')
        from app import app
        
        # Test basic app properties
        assert app is not None
        assert hasattr(app, 'config')
        
        print("✅ Flask app created successfully")
        print(f"   Debug mode: {app.config.get('DEBUG', False)}")
        print(f"   Secret key set: {'Yes' if app.config.get('SECRET_KEY') else 'No'}")
        
    except Exception as e:
        print(f"❌ Flask app test failed: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("🧪 Testing Audio-to-Text Transcript Tool Setup")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_directories,
        test_files,
        test_database,
        test_config,
        test_flask_app
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        else:
            print(f"❌ Test failed: {test.__name__}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\n📋 Next steps:")
        print("1. Set up Google Cloud Speech-to-Text API credentials")
        print("2. Update the .env file with your credentials")
        print("3. Run: python3 app.py")
        print("4. Open: http://localhost:5000")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 