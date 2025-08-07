// Audio-to-Text Transcript Tool - Frontend JavaScript

class TranscriptApp {
    constructor() {
        this.currentTranscript = null;
        this.audioPlayer = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadTranscripts();
        this.setupAudioPlayer();
        this.loadServices();
    }

    bindEvents() {
        // File upload
        document.getElementById('uploadForm').addEventListener('submit', (e) => this.handleUpload(e));
        
        // Search functionality
        document.getElementById('searchBtn').addEventListener('click', () => this.handleSearch());
        document.getElementById('searchInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleSearch();
        });
        
        // Refresh button
        document.getElementById('refreshBtn').addEventListener('click', () => this.loadTranscripts());
        
        // File input change
        document.getElementById('audioFile').addEventListener('change', (e) => this.handleFileSelect(e));
        
        // Service selection change
        document.getElementById('serviceSelect').addEventListener('change', (e) => this.handleServiceChange(e));
    }

    setupAudioPlayer() {
        this.audioPlayer = document.getElementById('audioPlayer');
        
        // Handle time updates for word highlighting
        this.audioPlayer.addEventListener('timeupdate', () => {
            this.updateWordHighlighting();
        });
    }

    handleFileSelect(event) {
        const file = event.target.files[0];
        if (file) {
            // Show file info
            const fileInfo = document.createElement('div');
            fileInfo.className = 'alert alert-info mt-2';
            fileInfo.innerHTML = `
                <i class="fas fa-file-audio me-2"></i>
                Selected: ${file.name} (${this.formatFileSize(file.size)})
            `;
            
            const form = document.getElementById('uploadForm');
            const existingInfo = form.querySelector('.alert');
            if (existingInfo) {
                existingInfo.remove();
            }
            form.appendChild(fileInfo);
        }
    }

    async handleUpload(event) {
        event.preventDefault();
        
        const formData = new FormData(event.target);
        const file = formData.get('file');
        
        if (!file) {
            this.showAlert('Please select a file to upload.', 'error');
            return;
        }

        // Show progress
        this.showUploadProgress();
        
        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (response.ok) {
                this.showAlert('File uploaded and transcribed successfully!', 'success');
                this.hideUploadProgress();
                this.loadTranscripts(); // Refresh the list
                event.target.reset();
                
                // Remove file info
                const fileInfo = event.target.querySelector('.alert');
                if (fileInfo) fileInfo.remove();
                
            } else {
                throw new Error(result.error || 'Upload failed');
            }
            
        } catch (error) {
            this.showAlert(`Upload failed: ${error.message}`, 'error');
            this.hideUploadProgress();
        }
    }

    showUploadProgress() {
        const progress = document.getElementById('uploadProgress');
        const progressBar = progress.querySelector('.progress-bar');
        
        progress.style.display = 'block';
        progressBar.style.width = '0%';
        
        // Animate progress bar
        let width = 0;
        const interval = setInterval(() => {
            if (width >= 90) {
                clearInterval(interval);
            } else {
                width += Math.random() * 10;
                progressBar.style.width = width + '%';
            }
        }, 200);
        
        this.progressInterval = interval;
    }

    hideUploadProgress() {
        const progress = document.getElementById('uploadProgress');
        const progressBar = progress.querySelector('.progress-bar');
        
        if (this.progressInterval) {
            clearInterval(this.progressInterval);
        }
        
        progressBar.style.width = '100%';
        setTimeout(() => {
            progress.style.display = 'none';
            progressBar.style.width = '0%';
        }, 500);
    }

    async handleSearch() {
        const keyword = document.getElementById('searchInput').value.trim();
        
        if (!keyword) {
            this.loadTranscripts(); // Show all if no keyword
            return;
        }
        
        try {
            const response = await fetch(`/search?q=${encodeURIComponent(keyword)}`);
            const results = await response.json();
            
            if (response.ok) {
                this.displayTranscripts(results, keyword);
            } else {
                throw new Error(results.error || 'Search failed');
            }
            
        } catch (error) {
            this.showAlert(`Search failed: ${error.message}`, 'error');
        }
    }

    async loadTranscripts() {
        try {
            const response = await fetch('/transcripts');
            const transcripts = await response.json();
            
            if (response.ok) {
                this.displayTranscripts(transcripts);
            } else {
                throw new Error(transcripts.error || 'Failed to load transcripts');
            }
            
        } catch (error) {
            this.showAlert(`Failed to load transcripts: ${error.message}`, 'error');
        }
    }

    async loadServices() {
        try {
            const response = await fetch('/services');
            const services = await response.json();
            this.updateServiceOptions(services);
        } catch (error) {
            console.log('Failed to load services, using defaults');
        }
    }

    updateServiceOptions(services) {
        const serviceSelect = document.getElementById('serviceSelect');
        const serviceInfo = document.getElementById('serviceInfo');
        
        // Clear existing options
        serviceSelect.innerHTML = '<option value="auto">Auto (Best Available)</option>';
        
        let infoText = '';
        
        services.forEach(service => {
            const option = document.createElement('option');
            option.value = service.id;
            option.textContent = service.name;
            serviceSelect.appendChild(option);
            
            if (service.id === 'whisper') {
                infoText += 'Whisper: Free, offline, slower. ';
            } else if (service.id === 'google') {
                infoText += 'Google: Fast, requires credentials. ';
            }
        });
        
        if (infoText) {
            serviceInfo.textContent = infoText;
        }
    }

    handleServiceChange(event) {
        const selectedService = event.target.value;
        const serviceInfo = document.getElementById('serviceInfo');
        
        if (selectedService === 'whisper') {
            serviceInfo.textContent = 'Whisper: Free, offline transcription. Slower but no credentials needed.';
        } else if (selectedService === 'google') {
            serviceInfo.textContent = 'Google: Fast cloud transcription. Requires Google Cloud credentials.';
        } else {
            serviceInfo.textContent = 'Auto: Will use the best available service.';
        }
    }

    displayTranscripts(transcripts, searchKeyword = null) {
        const container = document.getElementById('transcriptsList');
        
        if (transcripts.length === 0) {
            container.innerHTML = `
                <div class="text-center text-muted">
                    <i class="fas fa-microphone fa-3x mb-3"></i>
                    <p>${searchKeyword ? 'No transcripts found matching your search.' : 'No transcripts yet. Upload an audio file to get started!'}</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = transcripts.map(transcript => this.createTranscriptHTML(transcript, searchKeyword)).join('');
        
        // Bind event listeners to new elements
        this.bindTranscriptEvents();
    }

    createTranscriptHTML(transcript, searchKeyword = null) {
        const date = new Date(transcript.created_at).toLocaleString();
        const duration = this.formatDuration(transcript.duration);
        const fileSize = this.formatFileSize(transcript.file_size);
        
        let transcriptText = transcript.transcript_text || 'No transcript available';
        
        // Highlight search keywords
        if (searchKeyword) {
            const regex = new RegExp(`(${searchKeyword})`, 'gi');
            transcriptText = transcriptText.replace(regex, '<span class="highlight">$1</span>');
        }
        
        return `
            <div class="transcript-item" data-id="${transcript.id}">
                <div class="transcript-header">
                    <div class="d-flex justify-content-between align-items-start">
                        <div>
                            <h6 class="mb-1">${transcript.original_filename}</h6>
                            <div class="transcript-meta">
                                <i class="fas fa-clock me-1"></i>${duration} | 
                                <i class="fas fa-file me-1"></i>${fileSize} | 
                                <i class="fas fa-calendar me-1"></i>${date}
                            </div>
                        </div>
                        <div class="btn-group">
                            <button class="btn btn-sm btn-outline-primary play-btn" data-id="${transcript.id}">
                                <i class="fas fa-play me-1"></i>Play
                            </button>
                            <button class="btn btn-sm btn-outline-danger delete-btn" data-id="${transcript.id}">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </div>
                </div>
                <div class="transcript-content">
                    <div class="transcript-text">${transcriptText}</div>
                </div>
            </div>
        `;
    }

    bindTranscriptEvents() {
        // Play buttons
        document.querySelectorAll('.play-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const id = e.target.closest('.play-btn').dataset.id;
                this.playTranscript(id);
            });
        });
        
        // Delete buttons
        document.querySelectorAll('.delete-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const id = e.target.closest('.delete-btn').dataset.id;
                this.deleteTranscript(id);
            });
        });
    }

    async playTranscript(transcriptId) {
        try {
            const response = await fetch(`/transcript/${transcriptId}`);
            const transcript = await response.json();
            
            if (response.ok) {
                this.currentTranscript = transcript;
                this.showAudioModal(transcript);
            } else {
                throw new Error(transcript.error || 'Failed to load transcript');
            }
            
        } catch (error) {
            this.showAlert(`Failed to load transcript: ${error.message}`, 'error');
        }
    }

    showAudioModal(transcript) {
        const modal = new bootstrap.Modal(document.getElementById('audioModal'));
        const audioPlayer = document.getElementById('audioPlayer');
        const transcriptContent = document.getElementById('transcriptContent');
        
        // Set audio source
        audioPlayer.src = `/audio/${transcript.id}`;
        
        // Display transcript with word timestamps
        if (transcript.word_timestamps && transcript.word_timestamps.length > 0) {
            const wordsHTML = transcript.word_timestamps.map(word => 
                `<span class="word-timestamp" data-start="${word.start_time}" data-end="${word.end_time}">${word.word}</span>`
            ).join(' ');
            
            transcriptContent.innerHTML = `
                <div class="mb-2">
                    <strong>${transcript.original_filename}</strong>
                </div>
                <div class="transcript-text">${wordsHTML}</div>
            `;
            
            // Bind word click events
            transcriptContent.querySelectorAll('.word-timestamp').forEach(word => {
                word.addEventListener('click', (e) => {
                    const startTime = parseFloat(e.target.dataset.start);
                    this.audioPlayer.currentTime = startTime;
                    this.audioPlayer.play();
                });
            });
        } else {
            transcriptContent.innerHTML = `
                <div class="mb-2">
                    <strong>${transcript.original_filename}</strong>
                </div>
                <div class="transcript-text">${transcript.transcript}</div>
            `;
        }
        
        modal.show();
    }

    updateWordHighlighting() {
        if (!this.currentTranscript || !this.currentTranscript.word_timestamps) return;
        
        const currentTime = this.audioPlayer.currentTime;
        const words = document.querySelectorAll('.word-timestamp');
        
        words.forEach(word => {
            const startTime = parseFloat(word.dataset.start);
            const endTime = parseFloat(word.dataset.end);
            
            if (currentTime >= startTime && currentTime <= endTime) {
                word.classList.add('active');
            } else {
                word.classList.remove('active');
            }
        });
    }

    async deleteTranscript(transcriptId) {
        if (!confirm('Are you sure you want to delete this transcript? This action cannot be undone.')) {
            return;
        }
        
        try {
            const response = await fetch(`/delete/${transcriptId}`, {
                method: 'DELETE'
            });
            
            const result = await response.json();
            
            if (response.ok) {
                this.showAlert('Transcript deleted successfully!', 'success');
                this.loadTranscripts(); // Refresh the list
            } else {
                throw new Error(result.error || 'Delete failed');
            }
            
        } catch (error) {
            this.showAlert(`Delete failed: ${error.message}`, 'error');
        }
    }

    showAlert(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(alertDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    formatDuration(seconds) {
        if (!seconds) return 'Unknown';
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        const secs = Math.floor(seconds % 60);
        
        if (hours > 0) {
            return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        } else {
            return `${minutes}:${secs.toString().padStart(2, '0')}`;
        }
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new TranscriptApp();
}); 