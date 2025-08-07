import os
import json
import whisper
from pydub import AudioSegment
from config import Config

class WhisperTranscription:
    """Handle OpenAI Whisper transcription operations"""
    
    def __init__(self, model_size='base'):
        """Initialize the Whisper model
        
        Args:
            model_size (str): Size of the model ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.model_size = model_size
        try:
            print(f"Loading Whisper model: {model_size}")
            self.model = whisper.load_model(model_size)
            print(f"Whisper model {model_size} loaded successfully!")
        except Exception as e:
            raise ValueError(f"Failed to load Whisper model: {str(e)}")
    
    def convert_audio_format(self, audio_path):
        """Convert audio to the required format for Whisper"""
        try:
            # For WebM files, try to handle them more carefully
            if audio_path.endswith('.webm'):
                # Try to load with explicit format
                try:
                    audio = AudioSegment.from_file(audio_path, format='webm')
                except:
                    # If that fails, try without format specification
                    audio = AudioSegment.from_file(audio_path)
            else:
                # Load audio file
                audio = AudioSegment.from_file(audio_path)
            
            # Convert to mono if stereo
            if audio.channels > 1:
                audio = audio.set_channels(1)
            
            # Export as WAV (Whisper can handle various formats, but WAV is most reliable)
            output_path = audio_path.rsplit('.', 1)[0] + '_whisper.wav'
            audio.export(output_path, format='wav', parameters=['-ar', '16000'])
            
            return output_path
        except Exception as e:
            raise Exception(f"Error converting audio format: {str(e)}")
    
    def transcribe_audio(self, audio_path, language_code='en'):
        """Transcribe audio file using Whisper
        
        Args:
            audio_path (str): Path to the audio file
            language_code (str): Language code (e.g., 'en', 'es', 'fr', etc.) or None for auto-detection
        
        Returns:
            dict: Transcription result with transcript, word_timestamps, and confidence
        """
        try:
            # Convert audio to proper format if needed
            converted_path = self.convert_audio_format(audio_path)
            
            # Prepare transcription parameters
            transcribe_params = {
                'word_timestamps': True,
                'verbose': False
            }
            
            # Only add language parameter if it's not None (auto-detection)
            if language_code:
                transcribe_params['language'] = language_code
            
            # Transcribe using Whisper
            result = self.model.transcribe(
                converted_path,
                **transcribe_params
            )
            
            # Extract transcript
            transcript_text = result['text'].strip()
            
            # Extract word timestamps
            word_timestamps = []
            if 'segments' in result:
                for segment in result['segments']:
                    if 'words' in segment:
                        for word_info in segment['words']:
                            word_timestamps.append({
                                'word': word_info['word'],
                                'start_time': word_info['start'],
                                'end_time': word_info['end']
                            })
            
            # Calculate average confidence
            confidence = 0.0
            if 'segments' in result and result['segments']:
                confidences = [seg.get('avg_logprob', 0) for seg in result['segments']]
                confidence = sum(confidences) / len(confidences) if confidences else 0.0
                # Convert log probability to a more intuitive confidence score (0-1)
                confidence = min(1.0, max(0.0, (confidence + 1.0) / 2.0))
            
            # Clean up converted file
            if os.path.exists(converted_path):
                os.remove(converted_path)
            
            return {
                'transcript': transcript_text,
                'word_timestamps': word_timestamps,
                'confidence': confidence,
                'language_detected': result.get('language', language_code)
            }
            
        except Exception as e:
            # Clean up converted file on error
            converted_path = audio_path.rsplit('.', 1)[0] + '_whisper.wav'
            if os.path.exists(converted_path):
                os.remove(converted_path)
            raise Exception(f"Error transcribing audio with Whisper: {str(e)}")
    
    def get_supported_languages(self):
        """Get list of supported languages for Whisper"""
        return [
            'en', 'zh', 'de', 'es', 'ru', 'ko', 'fr', 'ja', 'pt', 'tr', 'pl', 'ca', 'nl', 'ar', 'sv', 'it', 'id', 'hi', 'fi', 'vi', 'he', 'uk', 'el', 'ms', 'cs', 'ro', 'da', 'hu', 'ta', 'no', 'th', 'ur', 'hr', 'bg', 'lt', 'la', 'mi', 'ml', 'cy', 'sk', 'te', 'fa', 'lv', 'bn', 'sr', 'az', 'sl', 'kn', 'et', 'mk', 'br', 'eu', 'is', 'hy', 'ne', 'mn', 'bs', 'kk', 'sq', 'sw', 'gl', 'mr', 'pa', 'si', 'km', 'sn', 'yo', 'so', 'af', 'oc', 'ka', 'be', 'tg', 'sd', 'gu', 'am', 'yi', 'lo', 'uz', 'fo', 'ht', 'ps', 'tk', 'nn', 'mt', 'sa', 'lb', 'my', 'bo', 'tl', 'mg', 'as', 'tt', 'haw', 'ln', 'ha', 'ba', 'jw', 'su'
        ]
    
    def get_available_models(self):
        """Get list of available Whisper models"""
        return ['tiny', 'base', 'small', 'medium', 'large']
    
    def detect_language(self, audio_path):
        """Detect the language of the audio file"""
        try:
            converted_path = self.convert_audio_format(audio_path)
            result = self.model.detect_language(converted_path)
            
            # Clean up converted file
            if os.path.exists(converted_path):
                os.remove(converted_path)
            
            return result
        except Exception as e:
            # Clean up converted file on error
            converted_path = audio_path.rsplit('.', 1)[0] + '_whisper.wav'
            if os.path.exists(converted_path):
                os.remove(converted_path)
            raise Exception(f"Error detecting language: {str(e)}") 