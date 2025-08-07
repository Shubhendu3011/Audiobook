#!/usr/bin/env python3
"""
Test script for Whisper transcription functionality
"""

import os
import sys
from whisper_transcription import WhisperTranscription

def test_whisper():
    """Test Whisper transcription with the test audio file"""
    
    print("🎤 Testing OpenAI Whisper Transcription")
    print("=" * 50)
    
    # Check if test audio file exists
    test_file = "test_audio.mp3"
    if not os.path.exists(test_file):
        print(f"❌ Test file {test_file} not found!")
        return False
    
    try:
        # Initialize Whisper
        print("📥 Loading Whisper model...")
        whisper = WhisperTranscription(model_size='base')
        print("✅ Whisper model loaded successfully!")
        
        # Test transcription
        print(f"🎵 Transcribing {test_file}...")
        result = whisper.transcribe_audio(test_file, language_code='en')
        
        print("\n📝 Transcription Result:")
        print("-" * 30)
        print(f"Text: {result['transcript']}")
        print(f"Confidence: {result['confidence']:.2f}")
        print(f"Language Detected: {result['language_detected']}")
        print(f"Word Count: {len(result['word_timestamps'])}")
        
        print("\n⏱️  Word Timestamps (first 5):")
        for i, word in enumerate(result['word_timestamps'][:5]):
            print(f"  {word['word']}: {word['start_time']:.2f}s - {word['end_time']:.2f}s")
        
        print("\n✅ Whisper test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_available_models():
    """Test getting available Whisper models"""
    try:
        whisper = WhisperTranscription()
        models = whisper.get_available_models()
        print(f"\n📋 Available Whisper Models: {', '.join(models)}")
        return True
    except Exception as e:
        print(f"❌ Error getting models: {str(e)}")
        return False

def test_supported_languages():
    """Test getting supported languages"""
    try:
        whisper = WhisperTranscription()
        languages = whisper.get_supported_languages()
        print(f"\n🌍 Supported Languages: {len(languages)} languages")
        print(f"Sample languages: {', '.join(languages[:10])}...")
        return True
    except Exception as e:
        print(f"❌ Error getting languages: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Whisper Tests...\n")
    
    # Test available models
    test_available_models()
    
    # Test supported languages
    test_supported_languages()
    
    # Test transcription
    success = test_whisper()
    
    if success:
        print("\n🎉 All tests passed! Whisper is working correctly.")
    else:
        print("\n💥 Some tests failed. Check the error messages above.")
        sys.exit(1) 