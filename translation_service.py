import os
import requests
import json
from typing import Optional, Dict, List
from config import Config

class TranslationService:
    """Handle translation operations with multiple providers"""
    
    def __init__(self, provider='google'):
        """Initialize translation service
        
        Args:
            provider (str): Translation provider ('google', 'libre', 'deepl', 'azure')
        """
        self.provider = provider
        self.api_key = None
        
        # Set up provider-specific configuration
        if provider == 'google':
            self.api_key = os.environ.get('GOOGLE_TRANSLATE_API_KEY')
            self.base_url = 'https://translation.googleapis.com/language/translate/v2'
        elif provider == 'libre':
            self.base_url = os.environ.get('LIBRE_TRANSLATE_URL', 'https://libretranslate.com/translate')
        elif provider == 'deepl':
            self.api_key = os.environ.get('DEEPL_API_KEY')
            self.base_url = 'https://api-free.deepl.com/v2/translate'
        elif provider == 'azure':
            self.api_key = os.environ.get('AZURE_TRANSLATOR_KEY')
            self.region = os.environ.get('AZURE_TRANSLATOR_REGION', 'global')
            self.base_url = f'https://api.cognitive.microsofttranslator.com/translate'
    
    def detect_language(self, text: str) -> Dict:
        """Detect the language of the input text"""
        try:
            if self.provider == 'google':
                return self._detect_google(text)
            elif self.provider == 'libre':
                return self._detect_libre(text)
            elif self.provider == 'azure':
                return self._detect_azure(text)
            else:
                # Fallback to simple detection
                return {'language': 'en', 'confidence': 0.5}
        except Exception as e:
            return {'language': 'en', 'confidence': 0.0, 'error': str(e)}
    
    def translate_text(self, text: str, target_lang: str, source_lang: Optional[str] = None) -> Dict:
        """Translate text to target language
        
        Args:
            text (str): Text to translate
            target_lang (str): Target language code (e.g., 'en', 'es', 'fr')
            source_lang (str, optional): Source language code. If None, will auto-detect
        
        Returns:
            dict: Translation result with translated text, detected language, etc.
        """
        try:
            if self.provider == 'google':
                return self._translate_google(text, target_lang, source_lang)
            elif self.provider == 'libre':
                return self._translate_libre(text, target_lang, source_lang)
            elif self.provider == 'deepl':
                return self._translate_deepl(text, target_lang, source_lang)
            elif self.provider == 'azure':
                return self._translate_azure(text, target_lang, source_lang)
            else:
                raise ValueError(f"Unsupported translation provider: {self.provider}")
        except Exception as e:
            return {
                'translated_text': text,
                'source_language': source_lang or 'unknown',
                'target_language': target_lang,
                'error': str(e)
            }
    
    def get_supported_languages(self) -> List[Dict]:
        """Get list of supported languages for translation"""
        try:
            if self.provider == 'google':
                return self._get_google_languages()
            elif self.provider == 'libre':
                return self._get_libre_languages()
            elif self.provider == 'deepl':
                return self._get_deepl_languages()
            elif self.provider == 'azure':
                return self._get_azure_languages()
            else:
                return self._get_default_languages()
        except Exception as e:
            return self._get_default_languages()
    
    def _detect_google(self, text: str) -> Dict:
        """Detect language using Google Translate API"""
        if not self.api_key:
            raise ValueError("Google Translate API key not configured")
        
        url = f"{self.base_url}/detect"
        params = {
            'key': self.api_key,
            'q': text
        }
        
        response = requests.post(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        detection = data['data']['detections'][0][0]
        
        return {
            'language': detection['language'],
            'confidence': detection['confidence']
        }
    
    def _translate_google(self, text: str, target_lang: str, source_lang: Optional[str] = None) -> Dict:
        """Translate using Google Translate API"""
        if not self.api_key:
            raise ValueError("Google Translate API key not configured")
        
        params = {
            'key': self.api_key,
            'q': text,
            'target': target_lang
        }
        
        if source_lang:
            params['source'] = source_lang
        
        response = requests.post(self.base_url, params=params)
        response.raise_for_status()
        
        data = response.json()
        translation = data['data']['translations'][0]
        
        return {
            'translated_text': translation['translatedText'],
            'source_language': translation.get('detectedSourceLanguage', source_lang),
            'target_language': target_lang,
            'provider': 'google'
        }
    
    def _detect_libre(self, text: str) -> Dict:
        """Detect language using LibreTranslate"""
        url = f"{self.base_url.replace('/translate', '/detect')}"
        data = {'q': text}
        
        response = requests.post(url, json=data)
        response.raise_for_status()
        
        detection = response.json()[0]
        
        return {
            'language': detection['language'],
            'confidence': detection['confidence']
        }
    
    def _translate_libre(self, text: str, target_lang: str, source_lang: Optional[str] = None) -> Dict:
        """Translate using LibreTranslate"""
        data = {
            'q': text,
            'target': target_lang
        }
        
        if source_lang:
            data['source'] = source_lang
        
        response = requests.post(self.base_url, json=data)
        response.raise_for_status()
        
        result = response.json()
        
        return {
            'translated_text': result['translatedText'],
            'source_language': result.get('detectedLanguage', {}).get('language', source_lang),
            'target_language': target_lang,
            'provider': 'libre'
        }
    
    def _translate_deepl(self, text: str, target_lang: str, source_lang: Optional[str] = None) -> Dict:
        """Translate using DeepL API"""
        if not self.api_key:
            raise ValueError("DeepL API key not configured")
        
        headers = {'Authorization': f'DeepL-Auth-Key {self.api_key}'}
        data = {
            'text': [text],
            'target_lang': target_lang.upper()
        }
        
        if source_lang:
            data['source_lang'] = source_lang.upper()
        
        response = requests.post(self.base_url, headers=headers, data=data)
        response.raise_for_status()
        
        result = response.json()
        translation = result['translations'][0]
        
        return {
            'translated_text': translation['text'],
            'source_language': translation.get('detected_source_language', source_lang),
            'target_language': target_lang,
            'provider': 'deepl'
        }
    
    def _translate_azure(self, text: str, target_lang: str, source_lang: Optional[str] = None) -> Dict:
        """Translate using Azure Translator"""
        if not self.api_key:
            raise ValueError("Azure Translator API key not configured")
        
        headers = {
            'Ocp-Apim-Subscription-Key': self.api_key,
            'Ocp-Apim-Subscription-Region': self.region,
            'Content-Type': 'application/json',
            'X-ClientTraceId': 'uuid'
        }
        
        params = {
            'api-version': '3.0',
            'to': target_lang
        }
        
        if source_lang:
            params['from'] = source_lang
        
        body = [{'text': text}]
        
        response = requests.post(self.base_url, headers=headers, params=params, json=body)
        response.raise_for_status()
        
        result = response.json()[0]
        translation = result['translations'][0]
        
        return {
            'translated_text': translation['text'],
            'source_language': result.get('detectedLanguage', {}).get('language', source_lang),
            'target_language': target_lang,
            'provider': 'azure'
        }
    
    def _get_google_languages(self) -> List[Dict]:
        """Get supported languages from Google Translate"""
        if not self.api_key:
            return self._get_default_languages()
        
        url = f"{self.base_url}/languages"
        params = {'key': self.api_key}
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return [
                {
                    'code': lang['language'],
                    'name': lang['name'],
                    'native_name': lang.get('name', lang['language'])
                }
                for lang in data['data']['languages']
            ]
        except:
            return self._get_default_languages()
    
    def _get_libre_languages(self) -> List[Dict]:
        """Get supported languages from LibreTranslate"""
        url = f"{self.base_url.replace('/translate', '/languages')}"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            
            languages = response.json()
            return [
                {
                    'code': lang['code'],
                    'name': lang['name'],
                    'native_name': lang.get('name', lang['code'])
                }
                for lang in languages
            ]
        except:
            return self._get_default_languages()
    
    def _get_deepl_languages(self) -> List[Dict]:
        """Get supported languages from DeepL"""
        if not self.api_key:
            return self._get_default_languages()
        
        headers = {'Authorization': f'DeepL-Auth-Key {self.api_key}'}
        
        try:
            response = requests.get('https://api-free.deepl.com/v2/languages', headers=headers)
            response.raise_for_status()
            
            languages = response.json()
            return [
                {
                    'code': lang['language'],
                    'name': lang['name'],
                    'native_name': lang.get('name', lang['language'])
                }
                for lang in languages
            ]
        except:
            return self._get_default_languages()
    
    def _get_azure_languages(self) -> List[Dict]:
        """Get supported languages from Azure Translator"""
        if not self.api_key:
            return self._get_default_languages()
        
        headers = {
            'Ocp-Apim-Subscription-Key': self.api_key,
            'Ocp-Apim-Subscription-Region': self.region
        }
        
        try:
            response = requests.get(
                'https://api.cognitive.microsofttranslator.com/languages?api-version=3.0&scope=translation',
                headers=headers
            )
            response.raise_for_status()
            
            data = response.json()
            languages = data['translation']
            
            return [
                {
                    'code': code,
                    'name': lang['name'],
                    'native_name': lang.get('nativeName', lang['name'])
                }
                for code, lang in languages.items()
            ]
        except:
            return self._get_default_languages()
    
    def _get_default_languages(self) -> List[Dict]:
        """Get default list of common languages"""
        return [
            {'code': 'en', 'name': 'English', 'native_name': 'English'},
            {'code': 'es', 'name': 'Spanish', 'native_name': 'Español'},
            {'code': 'fr', 'name': 'French', 'native_name': 'Français'},
            {'code': 'de', 'name': 'German', 'native_name': 'Deutsch'},
            {'code': 'it', 'name': 'Italian', 'native_name': 'Italiano'},
            {'code': 'pt', 'name': 'Portuguese', 'native_name': 'Português'},
            {'code': 'ru', 'name': 'Russian', 'native_name': 'Русский'},
            {'code': 'ja', 'name': 'Japanese', 'native_name': '日本語'},
            {'code': 'ko', 'name': 'Korean', 'native_name': '한국어'},
            {'code': 'zh', 'name': 'Chinese', 'native_name': '中文'},
            {'code': 'ar', 'name': 'Arabic', 'native_name': 'العربية'},
            {'code': 'hi', 'name': 'Hindi', 'native_name': 'हिन्दी'},
            {'code': 'th', 'name': 'Thai', 'native_name': 'ไทย'},
            {'code': 'vi', 'name': 'Vietnamese', 'native_name': 'Tiếng Việt'},
            {'code': 'nl', 'name': 'Dutch', 'native_name': 'Nederlands'},
            {'code': 'pl', 'name': 'Polish', 'native_name': 'Polski'},
            {'code': 'tr', 'name': 'Turkish', 'native_name': 'Türkçe'},
            {'code': 'sv', 'name': 'Swedish', 'native_name': 'Svenska'},
            {'code': 'da', 'name': 'Danish', 'native_name': 'Dansk'},
            {'code': 'no', 'name': 'Norwegian', 'native_name': 'Norsk'}
        ] 