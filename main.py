from flask import Flask, request, redirect, url_for, jsonify, render_template
import os
import json
import time
import openai
from src.preprocess.claim_extractor import ClaimExtractor
from src.preprocess.contradiction_detector import ContradictionDetector

# Configure OpenAI API key
openai.api_key = os.getenv("OPENAI_API_KEY")

# Initialize Flask app
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "static/uploads"
app.config["TRANSCRIPTS_FOLDER"] = "outputs/transcripts"
app.config["CLAIMS_FOLDER"] = "outputs/claims"
app.config["CONTRADICTIONS_FOLDER"] = "outputs/contradictions"

# Ensure directories exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["TRANSCRIPTS_FOLDER"], exist_ok=True)
os.makedirs(app.config["CLAIMS_FOLDER"], exist_ok=True)
os.makedirs(app.config["CONTRADICTIONS_FOLDER"], exist_ok=True)

# Initialize processors
claim_extractor = ClaimExtractor()
contradiction_detector = ContradictionDetector()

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
                
                # Extract claims from transcript
                claims_path = os.path.join(app.config['CLAIMS_FOLDER'], f"{subject}_session{session}_{timestamp}_claims.json")
                claims, _ = claim_extractor.process_transcript_file(transcript_path, claims_path)
                
                # Check if there are multiple sessions for this subject to detect contradictions
                subject_claim_files = []
                for filename in os.listdir(app.config['CLAIMS_FOLDER']):
                    if filename.startswith(f"{subject}_session") and filename.endswith("_claims.json"):
                        subject_claim_files.append(os.path.join(app.config['CLAIMS_FOLDER'], filename))
                
                # If there are multiple sessions, detect contradictions
                contradictions_result = None
                if len(subject_claim_files) > 1:
                    contradictions_result = contradiction_detector.process_claim_files(
                        subject_claim_files, 
                        app.config['CONTRADICTIONS_FOLDER']
                    )
                
                # Return success response with results
                return render_template('result.html', 
                                      subject=subject,
                                      session=session,
                                      transcript=transcript.text,
                                      claims=claims,
                                      contradictions=contradictions_result['contradictions'] if contradictions_result else None,
                                      truth_inference=contradictions_result['truth_inference'] if contradictions_result else None,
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
        
        # Check if claims exist for this transcript
        claims_filename = filename.replace(".txt", "_claims.json")
        claims_filepath = os.path.join(app.config["CLAIMS_FOLDER"], claims_filename)
        claims = None
        if os.path.exists(claims_filepath):
            with open(claims_filepath, "r", encoding="utf-8") as f:
                claims = json.load(f)
        
        # Check if contradictions exist for this subject
        contradictions_filepath = os.path.join(app.config["CONTRADICTIONS_FOLDER"], f"{subject}_contradictions.json")
        contradictions = None
        if os.path.exists(contradictions_filepath):
            with open(contradictions_filepath, "r", encoding="utf-8") as f:
                contradictions = json.load(f)
        
        # Check if truth inference exists for this subject
        truth_filepath = os.path.join(app.config["CONTRADICTIONS_FOLDER"], f"{subject}_truth.json")
        truth_inference = None
        if os.path.exists(truth_filepath):
            with open(truth_filepath, "r", encoding="utf-8") as f:
                truth_inference = json.load(f)
        
        return render_template('view_transcript.html', 
                              filename=filename,
                              subject=subject,
                              session=session,
                              content=content,
                              claims=claims,
                              contradictions=contradictions,
                              truth_inference=truth_inference)
    else:
        return jsonify({"error": "Transcript not found"}), 404

@app.route('/analyze/<subject>')
def analyze_subject(subject):
    """Analyze all sessions for a specific subject"""
    # Find all claim files for this subject
    subject_claim_files = []
    for filename in os.listdir(app.config['CLAIMS_FOLDER']):
        if filename.startswith(f"{subject}_session") and filename.endswith("_claims.json"):
            subject_claim_files.append(os.path.join(app.config['CLAIMS_FOLDER'], filename))
    
    if len(subject_claim_files) == 0:
        return jsonify({"error": "No claims found for this subject"}), 404
    
    # Detect contradictions and infer truth
    result = contradiction_detector.process_claim_files(
        subject_claim_files, 
        app.config['CONTRADICTIONS_FOLDER']
    )
    
    return render_template('analysis.html',
                          subject=subject,
                          contradictions=result['contradictions'],
                          truth_inference=result['truth_inference'])

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)