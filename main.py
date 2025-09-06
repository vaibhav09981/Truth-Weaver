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

import re
from flask import send_file, make_response

from src.preprocess.claim_extractor import extract_claims
from src.preprocess.contradiction_detector import detect_contradictions

def generate_submission_json(subject, session, transcript_text):
    # Use claim extractor and contradiction detector to analyze transcript_text
    claims = extract_claims(transcript_text)
    contradictions = detect_contradictions(claims)

    # Build revealed_truth dictionary from claims
    revealed_truth = {
        "programming_experience": claims.get("programming_experience", ""),
        "programming_language": claims.get("programming_language", ""),
        "skill_mastery": claims.get("skill_mastery", ""),
        "leadership_claims": claims.get("leadership_claims", ""),
        "team_experience": claims.get("team_experience", ""),
        "skills and other keywords": claims.get("skills_and_other_keywords", [])
    }

    # Build deception_patterns list from contradictions
    deception_patterns = []
    for contradiction in contradictions:
        deception_patterns.append({
            "lie_type": contradiction.get("lie_type", ""),
            "contradictory_claims": contradiction.get("contradictory_claims", [])
        })

    submission = {
        "shadow_id": f"{subject}_{session}",
        "revealed_truth": revealed_truth,
        "deception_patterns": deception_patterns
    }
    return submission

@app.route('/api/submission/<subject>/<session>', methods=['GET'])
def get_submission(subject, session):
    # For demo, read transcript file and generate submission JSON
    transcript_folder = app.config["TRANSCRIPTS_FOLDER"]
    pattern = re.compile(rf"{re.escape(subject)}_session{re.escape(session)}_\\d+\\.txt")
    transcript_file = None
    for filename in os.listdir(transcript_folder):
        if pattern.match(filename):
            transcript_file = os.path.join(transcript_folder, filename)
            break
    if not transcript_file:
        return {"error": "Transcript not found"}, 404

    with open(transcript_file, "r", encoding="utf-8") as f:
        transcript_text = f.read()

    submission_json = generate_submission_json(subject, session, transcript_text)
    response = make_response(json.dumps(submission_json, indent=2))
    response.headers['Content-Type'] = 'application/json'
    return response

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
