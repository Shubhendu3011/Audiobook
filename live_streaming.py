import asyncio
import json
import base64
import wave
import io
import numpy as np
from typing import Dict, List, Optional, Callable
from flask_socketio import SocketIO, emit, disconnect
from whisper_transcription import WhisperTranscription
from translation_service import TranslationService

class LiveStreamingService:
    """Handle live audio streaming for real-time transcription and translation"""
    
    def __init__(self, socketio: SocketIO):
        """Initialize live streaming service
        
        Args:
            socketio: Flask-SocketIO instance for WebSocket communication
        """
        self.socketio = socketio
        self.whisper = None
        self.translator = None
        self.active_sessions = {}  # Store active streaming sessions
        self.audio_buffers = {}    # Store audio buffers per session
        
        # Initialize services
        try:
            self.whisper = WhisperTranscription(model_size='base')
            print("Live streaming: Whisper initialized successfully")
        except Exception as e:
            print(f"Live streaming: Whisper initialization failed - {e}")
        
        try:
            self.translator = TranslationService(provider='google')
            print("Live streaming: Translation service initialized successfully")
        except Exception as e:
            print(f"Live streaming: Translation service initialization failed - {e}")
        
        # Set up WebSocket event handlers
        self._setup_websocket_handlers()
    
    def _setup_websocket_handlers(self):
        """Set up WebSocket event handlers"""
        
        @self.socketio.on('connect')
        def handle_connect(auth=None):
            """Handle client connection"""
            from flask import request
            session_id = request.sid
            self.active_sessions[session_id] = {
                'connected': True,
                'language': 'en',
                'target_language': 'en',
                'auto_translate': False
            }
            self.audio_buffers[session_id] = []
            print(f"Client connected: {session_id}")
            emit('connected', {'session_id': session_id})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            """Handle client disconnection"""
            from flask import request
            session_id = request.sid
            if session_id in self.active_sessions:
                del self.active_sessions[session_id]
            if session_id in self.audio_buffers:
                del self.audio_buffers[session_id]
            print(f"Client disconnected: {session_id}")
        
        @self.socketio.on('start_streaming')
        def handle_start_streaming(data):
            """Handle start streaming request"""
            from flask import request
            session_id = request.sid
            if session_id not in self.active_sessions:
                emit('error', {'message': 'Session not found'})
                return
            
            # Update session settings
            self.active_sessions[session_id].update({
                'language': data.get('language', 'en'),
                'target_language': data.get('target_language', 'en'),
                'auto_translate': data.get('auto_translate', False),
                'streaming': True
            })
            
            # Clear audio buffer
            self.audio_buffers[session_id] = []
            
            emit('streaming_started', {
                'session_id': session_id,
                'settings': self.active_sessions[session_id]
            })
            print(f"Streaming started for session: {session_id}")
        
        @self.socketio.on('stop_streaming')
        def handle_stop_streaming():
            """Handle stop streaming request"""
            from flask import request
            session_id = request.sid
            if session_id in self.active_sessions:
                self.active_sessions[session_id]['streaming'] = False
                self.audio_buffers[session_id] = []
                emit('streaming_stopped', {'session_id': session_id})
                print(f"Streaming stopped for session: {session_id}")
        
        @self.socketio.on('audio_chunk')
        def handle_audio_chunk(data):
            """Handle incoming audio chunk"""
            from flask import request
            session_id = request.sid
            if session_id not in self.active_sessions or not self.active_sessions[session_id].get('streaming'):
                print(f"Audio chunk ignored - session not streaming: {session_id}")
                return
            
            try:
                # Decode base64 audio data
                audio_data = base64.b64decode(data['audio'])
                print(f"Received audio chunk: {len(audio_data)} bytes for session {session_id}")
                
                # Add to buffer
                self.audio_buffers[session_id].append(audio_data)
                print(f"Buffer size: {len(self.audio_buffers[session_id])} chunks")
                
                # Process buffer if it's large enough (e.g., 3 seconds of audio)
                if len(self.audio_buffers[session_id]) >= 3:  # Adjust based on chunk size
                    print(f"Processing audio buffer for session {session_id}")
                    self._process_audio_buffer(session_id)
                
            except Exception as e:
                emit('error', {'message': f'Error processing audio: {str(e)}'})
                print(f"Error processing audio chunk: {e}")
                import traceback
                traceback.print_exc()
        
        @self.socketio.on('translate_text')
        def handle_translate_text(data):
            """Handle text translation request"""
            from flask import request
            session_id = request.sid
            text = data.get('text', '')
            target_lang = data.get('target_language', 'en')
            
            if not text or not self.translator:
                emit('translation_error', {'message': 'Translation service not available'})
                return
            
            try:
                result = self.translator.translate_text(text, target_lang)
                emit('translation_result', result)
            except Exception as e:
                emit('translation_error', {'message': str(e)})
    
    def _process_audio_buffer(self, session_id: str):
        """Process accumulated audio buffer"""
        if not self.whisper or session_id not in self.audio_buffers:
            return
        
        try:
            # Combine audio chunks (these are WebM blobs from browser)
            combined_audio = b''.join(self.audio_buffers[session_id])
            
            # Create temporary file for the WebM audio
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_file:
                temp_file.write(combined_audio)
                temp_file_path = temp_file.name
            
            try:
                # Transcribe using Whisper (it can handle WebM directly)
                session_settings = self.active_sessions[session_id]
                language_code = session_settings['language']
                
                # Handle "auto" language detection
                if language_code == 'auto' or language_code == 'Auto Detect':
                    language_code = None  # Let Whisper auto-detect
                
                result = self.whisper.transcribe_audio(
                    temp_file_path, 
                    language_code=language_code
                )
                
                print(f"Transcription result: {result}")
                
                # Send transcription result
                transcription_data = {
                    'transcript': result['transcript'],
                    'confidence': result['confidence'],
                    'language_detected': result['language_detected'],
                    'word_timestamps': result['word_timestamps']
                }
                
                emit('transcription_result', transcription_data, room=session_id)
                print(f"Emitted transcription: {result['transcript']}")
                
                # Auto-translate if enabled
                if (session_settings['auto_translate'] and 
                    self.translator and 
                    session_settings['target_language'] != session_settings['language']):
                    
                    translation_result = self.translator.translate_text(
                        result['transcript'],
                        session_settings['target_language'],
                        result['language_detected']
                    )
                    
                    emit('translation_result', translation_result, room=session_id)
                    print(f"Emitted translation: {translation_result}")
            
            finally:
                # Clean up temporary file
                if os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
            
            # Clear buffer
            self.audio_buffers[session_id] = []
            
        except Exception as e:
            emit('error', {'message': f'Error processing audio: {str(e)}'}, room=session_id)
            print(f"Error processing audio buffer: {e}")
            import traceback
            traceback.print_exc()
    
    def get_supported_languages(self) -> List[Dict]:
        """Get supported languages for transcription"""
        if self.whisper:
            return [
                {'code': lang, 'name': lang.upper(), 'native_name': lang.upper()}
                for lang in self.whisper.get_supported_languages()[:20]  # Limit to first 20
            ]
        return []
    
    def get_translation_languages(self) -> List[Dict]:
        """Get supported languages for translation"""
        if self.translator:
            return self.translator.get_supported_languages()
        return []
    
    def get_session_info(self, session_id: str) -> Optional[Dict]:
        """Get information about a streaming session"""
        return self.active_sessions.get(session_id)
    
    def cleanup_session(self, session_id: str):
        """Clean up resources for a session"""
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]
        if session_id in self.audio_buffers:
            del self.audio_buffers[session_id]

# WebSocket event handlers (these need to be at module level for Flask-SocketIO)
def setup_websocket_handlers(socketio: SocketIO, streaming_service: LiveStreamingService):
    """Set up WebSocket event handlers"""
    
    @socketio.on('connect')
    def handle_connect(auth=None):
        """Handle client connection"""
        from flask import request
        session_id = request.sid
        streaming_service.active_sessions[session_id] = {
            'connected': True,
            'language': 'en',
            'target_language': 'en',
            'auto_translate': False
        }
        streaming_service.audio_buffers[session_id] = []
        print(f"Client connected: {session_id}")
        emit('connected', {'session_id': session_id})
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection"""
        from flask import request
        session_id = request.sid
        streaming_service.cleanup_session(session_id)
        print(f"Client disconnected: {session_id}")
    
    @socketio.on('start_streaming')
    def handle_start_streaming(data):
        """Handle start streaming request"""
        from flask import request
        session_id = request.sid
        if session_id not in streaming_service.active_sessions:
            emit('error', {'message': 'Session not found'})
            return
        
        # Update session settings
        streaming_service.active_sessions[session_id].update({
            'language': data.get('language', 'en'),
            'target_language': data.get('target_language', 'en'),
            'auto_translate': data.get('auto_translate', False),
            'streaming': True
        })
        
        # Clear audio buffer
        streaming_service.audio_buffers[session_id] = []
        
        emit('streaming_started', {
            'session_id': session_id,
            'settings': streaming_service.active_sessions[session_id]
        })
        print(f"Streaming started for session: {session_id}")
    
    @socketio.on('stop_streaming')
    def handle_stop_streaming():
        """Handle stop streaming request"""
        from flask import request
        session_id = request.sid
        if session_id in streaming_service.active_sessions:
            streaming_service.active_sessions[session_id]['streaming'] = False
            streaming_service.audio_buffers[session_id] = []
            emit('streaming_stopped', {'session_id': session_id})
            print(f"Streaming stopped for session: {session_id}")
    
    @socketio.on('audio_chunk')
    def handle_audio_chunk(data):
        """Handle incoming audio chunk"""
        from flask import request
        session_id = request.sid
        if session_id not in streaming_service.active_sessions or not streaming_service.active_sessions[session_id].get('streaming'):
            return
        
        try:
            # Decode base64 audio data
            audio_data = base64.b64decode(data['audio'])
            
            # Add to buffer
            streaming_service.audio_buffers[session_id].append(audio_data)
            
            # Process buffer if it's large enough (e.g., 3 seconds of audio)
            if len(streaming_service.audio_buffers[session_id]) >= 3:  # Adjust based on chunk size
                streaming_service._process_audio_buffer(session_id)
            
        except Exception as e:
            emit('error', {'message': f'Error processing audio: {str(e)}'})
            print(f"Error processing audio chunk: {e}")
    
    @socketio.on('translate_text')
    def handle_translate_text(data):
        """Handle text translation request"""
        from flask import request
        session_id = request.sid
        text = data.get('text', '')
        target_lang = data.get('target_language', 'en')
        
        if not text or not streaming_service.translator:
            emit('translation_error', {'message': 'Translation service not available'})
            return
        
        try:
            result = streaming_service.translator.translate_text(text, target_lang)
            emit('translation_result', result)
        except Exception as e:
            emit('translation_error', {'message': str(e)}) 