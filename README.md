# Audio-to-Text Searchable Transcript Tool

A web application that converts audio files to searchable text transcripts using Google Speech-to-Text API, built with Python Flask and SQLite.

## 🎯 **Project Overview**

**Technologies**: Python, Google Speech-to-Text API, Flask, SQLite, HTML/CSS/JavaScript

## ✅ **Step-by-Step Implementation Plan**

---

### 🔹 **Phase 1: Project Initialization**

1. **Create a project folder and set up a Python virtual environment**
2. **Install required libraries**: Flask, Google Speech API client, Pydub, SQLite, Flask-CORS, etc.
3. **Organize folders**: for uploads, transcripts, templates (HTML), and static files (CSS/JS)

---

### 🔹 **Phase 2: Google Cloud API Setup**

4. **Create a Google Cloud account** (if not already)
5. **Create a project on Google Cloud Console**
6. **Enable the "Speech-to-Text API" for your project**
7. **Create a service account**, assign roles, and download the `credentials.json`
8. **Store `credentials.json` securely** in your backend folder
9. **Set the environment variable** to authenticate the API via Python

---

### 🔹 **Phase 3: Backend Development (Flask)**

10. **Set up Flask app structure**
11. **Create SQLite database** and schema to store transcripts
12. **Create endpoint to upload audio file**
13. **Use Pydub to convert uploaded audio to proper format (e.g., WAV mono 16kHz)**
14. **Send audio data to Google Speech-to-Text API**
15. **Store the returned transcript in SQLite**
16. **Create an API endpoint to search transcript data by keyword**
17. **Create endpoint to fetch and play audio with synced text**

---

### 🔹 **Phase 4: Frontend Integration**

18. **Create a basic HTML/JS interface with file upload form**
19. **Display transcribed text on the screen after upload**
20. **Add a search bar to look up specific keywords**
21. **Display all search matches in transcript along with audio playback**
22. **Make the UI responsive and user-friendly (optional: use Bootstrap or Tailwind)**

---

### 🔹 **Phase 5: Testing**

23. **Test with different audio formats (MP3, WAV)**
24. **Check edge cases like empty files, long durations, non-speech content**
25. **Verify SQLite storage, search functionality, and API reliability**

---

### 🔹 **Phase 6: Deployment**

26. **Choose deployment method**:
    * Option 1: Host using **Render**, **Heroku**, or **Railway**
    * Option 2: Use **Docker** + **NGINX** + **Cloud VM** (e.g., AWS EC2 or GCP Compute Engine)

27. **Set up deployment environment**
    * Install Python, Flask, required libraries
    * Copy over project files
    * Set `GOOGLE_APPLICATION_CREDENTIALS` environment variable
    * Configure port bindings and environment files

28. **Deploy database and initialize tables**

29. **Enable static file hosting and Flask routing**

30. **Test full deployment**: upload, transcribe, search, playback

---

### 🔹 **Phase 7: Optional Enhancements**

31. **Add user login/authentication** to manage private transcripts
32. **Enable downloading transcript as .txt/.pdf**
33. **Add support for long audio transcription via async processing**
34. **Integrate advanced search or fuzzy keyword matching**
35. **Deploy HTTPS with SSL for secure access**

---

## 🚀 **Getting Started**

### Prerequisites
- Python 3.8+
- Google Cloud Account
- Google Speech-to-Text API enabled

### Installation
1. Clone this repository
2. Set up virtual environment: `python -m venv venv`
3. Activate virtual environment: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Set up Google Cloud credentials
6. Run the application: `python app.py`

## 📁 **Project Structure**
```
Audiobook/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── config.py             # Configuration settings
├── database.py           # Database operations
├── speech_to_text.py     # Google Speech-to-Text integration
├── uploads/              # Audio file uploads
├── transcripts/          # Generated transcripts
├── templates/            # HTML templates
├── static/               # CSS, JS, and static files
└── credentials.json      # Google Cloud credentials (not in repo)
```

## 🔧 **API Endpoints**
- `POST /upload` - Upload audio file for transcription
- `GET /transcripts` - Get all transcripts
- `GET /transcript/<id>` - Get specific transcript
- `POST /search` - Search transcripts by keyword
- `GET /audio/<id>` - Get audio file for playback

## 📝 **License**
This project is licensed under the MIT License. 