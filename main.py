from flask import Flask, request, redirect, url_for, jsonify, render_template
import os
import openai
import json
import time

# Configure OpenAI API key
openai.api_key = os.getenv("OPENAI_API_KEY")

# Initialize Flask app
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "static/uploads"
app.config["TRANSCRIPTS_FOLDER"] = "outputs/transcripts"

# Ensure directories exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["TRANSCRIPTS_FOLDER"], exist_ok=True)

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        # Get form data
        subject = request.form.get('subject', 'unknown')
        session = request.form.get('session', '1')
        file = request.files['file']
        
        if file:
            # Create a timestamp for unique filenames
            timestamp = int(time.time())
            
            # Save the uploaded audio file
            audio_filename = f"{subject}_session{session}_{timestamp}.mp3"
            audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
            file.save(audio_path)
            
            # Process with Whisper for transcription
            try:
                with open(audio_path, "rb") as audio_file:
                    transcript = openai.Audio.transcribe("whisper-1", audio_file)
                
                # Save transcript to text file
                transcript_filename = f"{subject}_session{session}_{timestamp}.txt"
                transcript_path = os.path.join(app.config['TRANSCRIPTS_FOLDER'], transcript_filename)
                
                with open(transcript_path, "w", encoding="utf-8") as f:
                    f.write(transcript.text)
                
                # Return success response with transcript
                return render_template('result.html', 
                                      subject=subject,
                                      session=session,
                                      transcript=transcript.text,
                                      filename=audio_filename)
            
            except Exception as e:
                return jsonify({"error": str(e)}), 500
    
    # GET request - show upload form
    return render_template('index.html')

@app.route('/transcripts')
def list_transcripts():
    """List all available transcripts"""
    transcripts = []
    for filename in os.listdir(app.config["TRANSCRIPTS_FOLDER"]):
        if filename.endswith(".txt"):
            filepath = os.path.join(app.config["TRANSCRIPTS_FOLDER"], filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Parse filename to extract metadata
            parts = filename.split("_")
            subject = parts[0] if len(parts) > 0 else "unknown"
            session = parts[1] if len(parts) > 1 else "unknown"
            
            transcripts.append({
                "filename": filename,
                "subject": subject,
                "session": session,
                "content": content[:100] + "..." if len(content) > 100 else content
            })
    
    return render_template('transcripts.html', transcripts=transcripts)

@app.route('/transcript/<filename>')
def view_transcript(filename):
    """View a specific transcript"""
    filepath = os.path.join(app.config["TRANSCRIPTS_FOLDER"], filename)
    
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Parse filename to extract metadata
        parts = filename.split("_")
        subject = parts[0] if len(parts) > 0 else "unknown"
        session = parts[1] if len(parts) > 1 else "unknown"
        
        return render_template('view_transcript.html', 
                              filename=filename,
                              subject=subject,
                              session=session,
                              content=content)
    else:
        return jsonify({"error": "Transcript not found"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)