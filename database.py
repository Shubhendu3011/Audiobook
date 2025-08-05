import sqlite3
import os
from datetime import datetime
from config import Config

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with required tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create transcripts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transcripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            original_filename TEXT NOT NULL,
            transcript_text TEXT,
            word_timestamps TEXT,
            duration REAL,
            file_size INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def save_transcript(filename, original_filename, transcript_text, word_timestamps=None, duration=None, file_size=None):
    """Save transcript data to database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO transcripts (filename, original_filename, transcript_text, word_timestamps, duration, file_size)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (filename, original_filename, transcript_text, word_timestamps, duration, file_size))
    
    transcript_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return transcript_id

def get_transcript(transcript_id):
    """Get a specific transcript by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM transcripts WHERE id = ?', (transcript_id,))
    transcript = cursor.fetchone()
    
    conn.close()
    return transcript

def get_all_transcripts():
    """Get all transcripts"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM transcripts ORDER BY created_at DESC')
    transcripts = cursor.fetchall()
    
    conn.close()
    return transcripts

def search_transcripts(keyword):
    """Search transcripts by keyword"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM transcripts 
        WHERE transcript_text LIKE ? 
        ORDER BY created_at DESC
    ''', (f'%{keyword}%',))
    
    transcripts = cursor.fetchall()
    conn.close()
    return transcripts

def delete_transcript(transcript_id):
    """Delete a transcript and its associated files"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get transcript info before deletion
    cursor.execute('SELECT filename FROM transcripts WHERE id = ?', (transcript_id,))
    result = cursor.fetchone()
    
    if result:
        filename = result['filename']
        
        # Delete from database
        cursor.execute('DELETE FROM transcripts WHERE id = ?', (transcript_id,))
        conn.commit()
        
        # Delete audio file
        audio_path = os.path.join(Config.UPLOAD_FOLDER, filename)
        if os.path.exists(audio_path):
            os.remove(audio_path)
        
        # Delete transcript file
        transcript_path = os.path.join(Config.TRANSCRIPTS_FOLDER, f"{transcript_id}.json")
        if os.path.exists(transcript_path):
            os.remove(transcript_path)
    
    conn.close()
    return result is not None 