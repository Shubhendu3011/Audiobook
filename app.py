import os
import json
import uuid
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory, abort
from flask_cors import CORS
from werkzeug.utils import secure_filename
from pydub import AudioSegment

from config import Config
from database import init_db, save_transcript, get_transcript, get_all_transcripts, search_transcripts, delete_transcript
from speech_to_text import SpeechToText

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
Config.init_app(app)

# Enable CORS
CORS(app)

# Initialize database
init_db()

# Initialize Speech-to-Text client
try:
    speech_client = SpeechToText()
except ValueError as e:
    print(f"Warning: {e}")
    speech_client = None

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and transcription"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    if not speech_client:
        return jsonify({'error': 'Speech-to-Text service not configured'}), 500
    
    try:
        # Generate unique filename
        original_filename = secure_filename(file.filename)
        file_extension = original_filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(Config.UPLOAD_FOLDER, unique_filename)
        
        # Save uploaded file
        file.save(file_path)
        
        # Get file size and duration
        file_size = os.path.getsize(file_path)
        audio = AudioSegment.from_file(file_path)
        duration = len(audio) / 1000.0  # Convert to seconds
        
        # Transcribe audio
        language_code = request.form.get('language', 'en-US')
        result = speech_client.transcribe_audio(file_path, language_code)
        
        # Save to database
        transcript_id = save_transcript(
            filename=unique_filename,
            original_filename=original_filename,
            transcript_text=result['transcript'],
            word_timestamps=json.dumps(result['word_timestamps']),
            duration=duration,
            file_size=file_size
        )
        
        # Save detailed transcript to file
        transcript_data = {
            'id': transcript_id,
            'filename': unique_filename,
            'original_filename': original_filename,
            'transcript': result['transcript'],
            'word_timestamps': result['word_timestamps'],
            'confidence': result['confidence'],
            'duration': duration,
            'file_size': file_size,
            'language_code': language_code,
            'created_at': datetime.now().isoformat()
        }
        
        transcript_file_path = os.path.join(Config.TRANSCRIPTS_FOLDER, f"{transcript_id}.json")
        with open(transcript_file_path, 'w') as f:
            json.dump(transcript_data, f, indent=2)
        
        return jsonify({
            'success': True,
            'transcript_id': transcript_id,
            'transcript': result['transcript'],
            'confidence': result['confidence'],
            'duration': duration
        })
        
    except Exception as e:
        # Clean up file on error
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({'error': str(e)}), 500

@app.route('/transcripts')
def get_transcripts():
    """Get all transcripts"""
    try:
        transcripts = get_all_transcripts()
        return jsonify([dict(t) for t in transcripts])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/transcript/<int:transcript_id>')
def get_transcript_by_id(transcript_id):
    """Get specific transcript"""
    try:
        transcript = get_transcript(transcript_id)
        if not transcript:
            return jsonify({'error': 'Transcript not found'}), 404
        
        # Load detailed transcript data
        transcript_file_path = os.path.join(Config.TRANSCRIPTS_FOLDER, f"{transcript_id}.json")
        if os.path.exists(transcript_file_path):
            with open(transcript_file_path, 'r') as f:
                detailed_data = json.load(f)
            return jsonify(detailed_data)
        else:
            return jsonify(dict(transcript))
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/search')
def search():
    """Search transcripts by keyword"""
    keyword = request.args.get('q', '')
    if not keyword:
        return jsonify({'error': 'Search keyword required'}), 400
    
    try:
        results = search_transcripts(keyword)
        return jsonify([dict(t) for t in results])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/audio/<int:transcript_id>')
def get_audio(transcript_id):
    """Get audio file for playback"""
    try:
        transcript = get_transcript(transcript_id)
        if not transcript:
            abort(404)
        
        return send_from_directory(Config.UPLOAD_FOLDER, transcript['filename'])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/delete/<int:transcript_id>', methods=['DELETE'])
def delete_transcript_by_id(transcript_id):
    """Delete a transcript"""
    try:
        success = delete_transcript(transcript_id)
        if not success:
            return jsonify({'error': 'Transcript not found'}), 404
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/languages')
def get_languages():
    """Get supported languages"""
    if speech_client:
        return jsonify(speech_client.get_supported_languages())
    else:
        return jsonify(['en-US'])  # Default to English only

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({'error': 'File too large. Maximum size is 100MB.'}), 413

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=Config.DEBUG, host='0.0.0.0', port=5001) 