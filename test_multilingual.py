#!/usr/bin/env python3
"""
Test script for Multilingual Speech Translation System
"""

import os
import sys
import json
from whisper_transcription import WhisperTranscription
from translation_service import TranslationService

def test_whisper_transcription():
    """Test Whisper transcription with different languages"""
    print("🎤 Testing Whisper Transcription")
    print("=" * 50)
    
    test_file = "test_audio.mp3"
    if not os.path.exists(test_file):
        print(f"❌ Test file {test_file} not found!")
        return False
    
    try:
        whisper = WhisperTranscription(model_size='base')
        print("✅ Whisper model loaded successfully!")
        
        # Test transcription
        print(f"🎵 Transcribing {test_file}...")
        result = whisper.transcribe_audio(test_file, language_code='en')
        
        print(f"📝 Original Text: {result['transcript']}")
        print(f"🎯 Confidence: {result['confidence']:.2f}")
        print(f"🌍 Language Detected: {result['language_detected']}")
        print(f"⏱️  Word Count: {len(result['word_timestamps'])}")
        
        return result['transcript']
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None

def test_translation_service():
    """Test translation service with different providers"""
    print("\n🌐 Testing Translation Service")
    print("=" * 50)
    
    test_text = "Hello, this is a test of the translation service."
    
    # Test different providers
    providers = ['google', 'libre']
    
    for provider in providers:
        try:
            print(f"\n🔧 Testing {provider.upper()} translation...")
            translator = TranslationService(provider=provider)
            
            # Test language detection
            detection = translator.detect_language(test_text)
            print(f"🔍 Language Detection: {detection}")
            
            # Test translation to Spanish
            translation = translator.translate_text(test_text, 'es')
            print(f"🇪🇸 Spanish: {translation['translated_text']}")
            
            # Test translation to French
            translation = translator.translate_text(test_text, 'fr')
            print(f"🇫🇷 French: {translation['translated_text']}")
            
            # Test translation to German
            translation = translator.translate_text(test_text, 'de')
            print(f"🇩🇪 German: {translation['translated_text']}")
            
            print(f"✅ {provider.upper()} translation working!")
            
        except Exception as e:
            print(f"❌ {provider.upper()} translation failed: {str(e)}")
    
    return True

def test_language_detection():
    """Test language detection with different text samples"""
    print("\n🔍 Testing Language Detection")
    print("=" * 50)
    
    test_samples = [
        ("Hello, how are you today?", "English"),
        ("Hola, ¿cómo estás hoy?", "Spanish"),
        ("Bonjour, comment allez-vous aujourd'hui?", "French"),
        ("Hallo, wie geht es dir heute?", "German"),
        ("Ciao, come stai oggi?", "Italian"),
        ("Olá, como você está hoje?", "Portuguese"),
        ("こんにちは、今日はお元気ですか？", "Japanese"),
        ("안녕하세요, 오늘 어떠세요?", "Korean"),
        ("你好，今天好吗？", "Chinese"),
        ("Привет, как дела сегодня?", "Russian"),
        ("مرحبا، كيف حالك اليوم؟", "Arabic"),
        ("नमस्ते, आज आप कैसे हैं?", "Hindi")
    ]
    
    try:
        translator = TranslationService(provider='google')
        
        for text, expected_lang in test_samples:
            try:
                detection = translator.detect_language(text)
                print(f"📝 '{text[:30]}...' → {detection['language']} (Expected: {expected_lang})")
            except Exception as e:
                print(f"❌ Failed to detect language for '{text[:30]}...': {str(e)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Language detection test failed: {str(e)}")
        return False

def test_multilingual_translation():
    """Test translation between multiple language pairs"""
    print("\n🔄 Testing Multilingual Translation")
    print("=" * 50)
    
    test_phrases = [
        ("Hello, welcome to our translation service!", "en"),
        ("Hola, bienvenido a nuestro servicio de traducción!", "es"),
        ("Bonjour, bienvenue dans notre service de traduction!", "fr"),
        ("Hallo, willkommen bei unserem Übersetzungsdienst!", "de")
    ]
    
    try:
        translator = TranslationService(provider='google')
        
        for phrase, source_lang in test_phrases:
            print(f"\n📝 Original ({source_lang}): {phrase}")
            
            # Translate to different target languages
            target_langs = ['en', 'es', 'fr', 'de', 'it', 'pt', 'ja', 'ko', 'zh', 'ru']
            
            for target_lang in target_langs:
                if target_lang != source_lang:
                    try:
                        result = translator.translate_text(phrase, target_lang, source_lang)
                        print(f"  → {target_lang.upper()}: {result['translated_text']}")
                    except Exception as e:
                        print(f"  → {target_lang.upper()}: Error - {str(e)}")
            
            print("-" * 40)
        
        return True
        
    except Exception as e:
        print(f"❌ Multilingual translation test failed: {str(e)}")
        return False

def test_supported_languages():
    """Test getting supported languages from different providers"""
    print("\n🌍 Testing Supported Languages")
    print("=" * 50)
    
    providers = ['google', 'libre']
    
    for provider in providers:
        try:
            print(f"\n🔧 {provider.upper()} Supported Languages:")
            translator = TranslationService(provider=provider)
            languages = translator.get_supported_languages()
            
            print(f"📊 Total languages: {len(languages)}")
            
            # Show first 10 languages
            for i, lang in enumerate(languages[:10]):
                print(f"  {i+1}. {lang['name']} ({lang['code']}) - {lang['native_name']}")
            
            if len(languages) > 10:
                print(f"  ... and {len(languages) - 10} more languages")
            
        except Exception as e:
            print(f"❌ Failed to get {provider} languages: {str(e)}")

def test_end_to_end_workflow():
    """Test complete workflow: transcription → translation"""
    print("\n🔄 Testing End-to-End Workflow")
    print("=" * 50)
    
    test_file = "test_audio.mp3"
    if not os.path.exists(test_file):
        print(f"❌ Test file {test_file} not found!")
        return False
    
    try:
        # Step 1: Transcribe audio
        print("1️⃣ Transcribing audio...")
        whisper = WhisperTranscription(model_size='base')
        transcription = whisper.transcribe_audio(test_file, language_code='en')
        
        original_text = transcription['transcript']
        detected_lang = transcription['language_detected']
        
        print(f"   📝 Original: {original_text}")
        print(f"   🌍 Detected Language: {detected_lang}")
        
        # Step 2: Translate to multiple languages
        print("\n2️⃣ Translating to multiple languages...")
        translator = TranslationService(provider='google')
        
        target_languages = ['es', 'fr', 'de', 'it', 'pt', 'ja', 'ko', 'zh', 'ru', 'ar', 'hi']
        
        for target_lang in target_languages:
            try:
                result = translator.translate_text(original_text, target_lang, detected_lang)
                print(f"   🇺🇳 {target_lang.upper()}: {result['translated_text']}")
            except Exception as e:
                print(f"   ❌ {target_lang.upper()}: Error - {str(e)}")
        
        print("\n✅ End-to-end workflow completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ End-to-end workflow failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Multilingual Speech Translation Tests")
    print("=" * 60)
    
    tests = [
        ("Whisper Transcription", test_whisper_transcription),
        ("Translation Service", test_translation_service),
        ("Language Detection", test_language_detection),
        ("Multilingual Translation", test_multilingual_translation),
        ("Supported Languages", test_supported_languages),
        ("End-to-End Workflow", test_end_to_end_workflow)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your multilingual system is working perfectly!")
    else:
        print("⚠️  Some tests failed. Check the error messages above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 