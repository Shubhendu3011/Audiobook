import os
import json
from google.cloud import speech
from pydub import AudioSegment
from config import Config

class SpeechToText:
    """Handle Google Cloud Speech-to-Text API operations"""
    
    def __init__(self):
        """Initialize the Speech-to-Text client"""
        if not Config.GOOGLE_APPLICATION_CREDENTIALS:
            raise ValueError("GOOGLE_APPLICATION_CREDENTIALS environment variable not set")
        
        try:
            self.client = speech.SpeechClient()
        except Exception as e:
            raise ValueError(f"Failed to initialize Speech-to-Text client: {str(e)}")
    
    def convert_audio_format(self, audio_path):
        """Convert audio to the required format for Google Speech API"""
        try:
            # Load audio file
            audio = AudioSegment.from_file(audio_path)
            
            # Convert to mono if stereo
            if audio.channels > 1:
                audio = audio.set_channels(1)
            
            # Resample to 16kHz if needed
            if audio.frame_rate != Config.AUDIO_SAMPLE_RATE:
                audio = audio.set_frame_rate(Config.AUDIO_SAMPLE_RATE)
            
            # Export as WAV
            output_path = audio_path.rsplit('.', 1)[0] + '_converted.wav'
            audio.export(output_path, format='wav')
            
            return output_path
        except Exception as e:
            raise Exception(f"Error converting audio format: {str(e)}")
    
    def transcribe_audio(self, audio_path, language_code='en-US'):
        """Transcribe audio file using Google Speech-to-Text API"""
        try:
            # Convert audio to proper format
            converted_path = self.convert_audio_format(audio_path)
            
            # Read the audio file
            with open(converted_path, 'rb') as audio_file:
                content = audio_file.read()
            
            # Configure the recognition
            audio = speech.RecognitionAudio(content=content)
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=Config.AUDIO_SAMPLE_RATE,
                language_code=language_code,
                enable_word_time_offsets=True,
                enable_automatic_punctuation=True,
                model='latest_long'
            )
            
            # Perform the transcription
            response = self.client.recognize(config=config, audio=audio)
            
            # Extract transcript and word timestamps
            transcript_text = ""
            word_timestamps = []
            
            for result in response.results:
                transcript_text += result.alternatives[0].transcript + " "
                
                # Extract word timestamps
                for word_info in result.alternatives[0].words:
                    word_timestamps.append({
                        'word': word_info.word,
                        'start_time': word_info.start_time.total_seconds(),
                        'end_time': word_info.end_time.total_seconds()
                    })
            
            # Clean up converted file
            if os.path.exists(converted_path):
                os.remove(converted_path)
            
            return {
                'transcript': transcript_text.strip(),
                'word_timestamps': word_timestamps,
                'confidence': response.results[0].alternatives[0].confidence if response.results else 0.0
            }
            
        except Exception as e:
            # Clean up converted file on error
            converted_path = audio_path.rsplit('.', 1)[0] + '_converted.wav'
            if os.path.exists(converted_path):
                os.remove(converted_path)
            raise Exception(f"Error transcribing audio: {str(e)}")
    
    def get_supported_languages(self):
        """Get list of supported languages"""
        return [
            'en-US', 'en-GB', 'es-ES', 'fr-FR', 'de-DE', 'it-IT', 'pt-BR', 'ja-JP',
            'ko-KR', 'zh-CN', 'zh-TW', 'ru-RU', 'ar-SA', 'hi-IN', 'th-TH', 'vi-VN'
        ]
    
    def detect_language(self, audio_path):
        """Detect the language of the audio"""
        try:
            # Convert audio to proper format
            converted_path = self.convert_audio_format(audio_path)
            
            # Read the audio file
            with open(converted_path, 'rb') as audio_file:
                content = audio_file.read()
            
            # Configure the recognition
            audio = speech.RecognitionAudio(content=content)
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=Config.AUDIO_SAMPLE_RATE,
                language_hints=['en-US', 'es-ES', 'fr-FR', 'de-DE', 'it-IT']
            )
            
            # Perform the transcription
            response = self.client.recognize(config=config, audio=audio)
            
            # Clean up converted file
            if os.path.exists(converted_path):
                os.remove(converted_path)
            
            if response.results:
                return response.results[0].language_code
            else:
                return 'en-US'  # Default to English
                
        except Exception as e:
            # Clean up converted file on error
            converted_path = audio_path.rsplit('.', 1)[0] + '_converted.wav'
            if os.path.exists(converted_path):
                os.remove(converted_path)
            return 'en-US'  # Default to English on error 