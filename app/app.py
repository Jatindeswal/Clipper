from flask import Flask, render_template, request, jsonify, send_file
import os
import yt_dlp
import ffmpeg
import tempfile
import uuid
from pathlib import Path

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/clip', methods=['POST'])
def clip_video():
    try:
        data = request.get_json()
        
        # Validate input
        if not data or 'url' not in data:
            return jsonify({'error': 'YouTube URL is required'}), 400
            
        url = data['url']
        timestamps = data.get('timestamps', [])
        format_choice = data.get('format', 'mp4')
        quality = data.get('quality', '720p')
        audio_only = data.get('audio_only', False)
        
        if not timestamps:
            return jsonify({'error': 'At least one timestamp is required'}), 400
        
        # Process each timestamp
        clipped_files = []
        for i, timestamp in enumerate(timestamps):
            # Generate unique filename
            file_id = str(uuid.uuid4())
            output_filename = f"clip_{file_id}.{format_choice}"
            output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
            
            # Download and clip video
            success = download_and_clip(
                url, timestamp, output_path, 
                format_choice, quality, audio_only
            )
            
            if success:
                clipped_files.append({
                    'filename': output_filename,
                    'path': output_path,
                    'timestamp': timestamp
                })
            else:
                return jsonify({'error': f'Failed to process timestamp {timestamp}'}), 500
        
        # Return files for download
        if len(clipped_files) == 1:
            return send_file(
                clipped_files[0]['path'],
                as_attachment=True,
                download_name=clipped_files[0]['filename']
            )
        else:
            # For multiple files, we'd need to zip them
            # For now, return the first one or implement zip functionality
            return send_file(
                clipped_files[0]['path'],
                as_attachment=True,
                download_name=clipped_files[0]['filename']
            )
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def download_and_clip(url, timestamp, output_path, format_choice, quality, audio_only):
    """Download YouTube video and extract clip based on timestamp"""
    try:
        # Create temporary directory for processing
        with tempfile.TemporaryDirectory() as temp_dir:
            # Download video using yt-dlp
            video_path = os.path.join(temp_dir, "video.%(ext)s")
            
            ydl_opts = {
                'format': 'best[height<=720]' if quality == '720p' else 'best',
                'outtmpl': video_path,
                'quiet': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Find the downloaded file
            downloaded_files = list(Path(temp_dir).glob("video.*"))
            if not downloaded_files:
                return False
                
            video_file = str(downloaded_files[0])
            
            # Parse timestamp (support HH:MM:SS, MM:SS, or seconds)
            start_time = parse_timestamp(timestamp)
            
            # For demo, we'll extract a 10-second clip
            duration = 10
            
            # Use FFmpeg to extract clip
            if audio_only:
                # Extract audio only
                (
                    ffmpeg
                    .input(video_file, ss=start_time, t=duration)
                    .output(output_path, acodec='libmp3lame' if format_choice == 'mp3' else 'copy')
                    .overwrite_output()
                    .run(quiet=True)
                )
            else:
                # Extract video with audio
                (
                    ffmpeg
                    .input(video_file, ss=start_time, t=duration)
                    .output(output_path, vcodec='libx264', acodec='aac')
                    .overwrite_output()
                    .run(quiet=True)
                )
            
            return os.path.exists(output_path)
            
    except Exception as e:
        print(f"Error in download_and_clip: {e}")
        return False

def parse_timestamp(timestamp_str):
    """Convert timestamp string to seconds"""
    try:
        parts = timestamp_str.split(':')
        if len(parts) == 3:
            # HH:MM:SS
            hours, minutes, seconds = map(int, parts)
            return hours * 3600 + minutes * 60 + seconds
        elif len(parts) == 2:
            # MM:SS
            minutes, seconds = map(int, parts)
            return minutes * 60 + seconds
        else:
            # Assume seconds
            return float(timestamp_str)
    except ValueError:
        # If parsing fails, return 0
        return 0

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)