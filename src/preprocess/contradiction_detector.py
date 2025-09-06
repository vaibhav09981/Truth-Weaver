import os
import json
import openai

class ContradictionDetector:
    """Detect contradictions between claims from different sessions"""
    
    def __init__(self, api_key=None):
        """Initialize the contradiction detector"""
        if api_key:
            openai.api_key = api_key
        elif os.getenv("OPENAI_API_KEY"):
            openai.api_key = os.getenv("OPENAI_API_KEY")
        else:
            raise ValueError("OpenAI API key is required")
    
    def detect_contradictions(self, claims_list):
        """Detect contradictions between multiple sets of claims"""
        # Flatten all claims into a single list with session identifiers
        all_claims = []
        for session_id, claims in enumerate(claims_list):
            for claim in claims:
                all_claims.append({
                    "session": session_id + 1,
                    "claim": claim["claim"],
                    "confidence": claim.get("confidence", 0.5)
                })
        
        # If there are no claims or only claims from one session, return empty results
        if len(all_claims) == 0 or len(set(claim["session"] for claim in all_claims)) <= 1:
            return []
        
        try:
            # Use GPT to identify contradictions
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert at identifying contradictions between statements. "
                                          "Analyze the provided claims from different sessions and identify any contradictions. "
                                          "Return ONLY a JSON array with the format: "
                                          "[{\"claim1\": \"First contradictory claim\", "
                                          "\"session1\": X, "
                                          "\"claim2\": \"Second contradictory claim\", "
                                          "\"session2\": Y, "
                                          "\"explanation\": \"Brief explanation of the contradiction\", "
                                          "\"severity\": 0.XX}]. "
                                          "Severity should be between 0.1 and 1.0 based on how significant "
                                          "and direct the contradiction is."},
                    {"role": "user", "content": json.dumps(all_claims)}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            # Extract the JSON content from the response
            content = response.choices[0].message.content
            
            # Parse the JSON string into a Python object
            try:
                contradictions = json.loads(content)
                return contradictions
            except json.JSONDecodeError:
                # If the response isn't valid JSON, try to extract JSON from the text
                import re
                json_match = re.search(r'\[\s*{.*}\s*\]', content, re.DOTALL)
                if json_match:
                    try:
                        contradictions = json.loads(json_match.group(0))
                        return contradictions
                    except json.JSONDecodeError:
                        pass
                
                # If all else fails, return an empty list
                return []
                
        except Exception as e:
            print(f"Error detecting contradictions: {str(e)}")
            return []
    
    def infer_truth(self, claims_list, contradictions):
        """Infer the most likely truth from claims and contradictions"""
        # Flatten all claims
        all_claims = []
        for session_id, claims in enumerate(claims_list):
            for claim in claims:
                all_claims.append({
                    "session": session_id + 1,
                    "claim": claim["claim"],
                    "confidence": claim.get("confidence", 0.5)
                })
        
        try:
            # Use GPT to infer the most likely truth
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert at determining the most likely truth from conflicting statements. "
                                          "Analyze the provided claims and contradictions and determine the most likely truth for each topic. "
                                          "Return ONLY a JSON object with the format: "
                                          "{\"inferred_truths\": [{\"topic\": \"Topic description\", "
                                          "\"truth\": \"Most likely truth statement\", "
                                          "\"confidence\": 0.XX, "
                                          "\"explanation\": \"Brief explanation of reasoning\"}]}"},
                    {"role": "user", "content": f"Claims: {json.dumps(all_claims)}\n\nContradictions: {json.dumps(contradictions)}"}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            # Extract the JSON content from the response
            content = response.choices[0].message.content
            
            # Parse the JSON string into a Python object
            try:
                truth_inference = json.loads(content)
                return truth_inference
            except json.JSONDecodeError:
                # If the response isn't valid JSON, try to extract JSON from the text
                import re
                json_match = re.search(r'{\s*"inferred_truths"\s*:\s*\[.*\]\s*}', content, re.DOTALL)
                if json_match:
                    try:
                        truth_inference = json.loads(json_match.group(0))
                        return truth_inference
                    except json.JSONDecodeError:
                        pass
                
                # If all else fails, return an empty object
                return {"inferred_truths": []}
                
        except Exception as e:
            print(f"Error inferring truth: {str(e)}")
            return {"inferred_truths": []}
    
    def process_claim_files(self, claim_files, output_dir=None):
        """Process multiple claim files to detect contradictions and infer truth"""
        # Read all claim files
        claims_list = []
        for claim_file in claim_files:
            with open(claim_file, 'r', encoding='utf-8') as f:
                claims = json.load(f)
                claims_list.append(claims)
        
        # Detect contradictions
        contradictions = self.detect_contradictions(claims_list)
        
        # Infer truth
        truth_inference = self.infer_truth(claims_list, contradictions)
        
        # Determine output directory if not provided
        if output_dir is None:
            # Use the directory of the first claim file
            output_dir = os.path.dirname(claim_files[0])
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Extract subject ID from filename (assuming format: subject_sessionX_claims.json)
        filename = os.path.basename(claim_files[0])
        parts = filename.split('_')
        subject_id = parts[0] if len(parts) > 0 else "unknown"
        
        # Save contradictions to JSON file
        contradictions_path = os.path.join(output_dir, f"{subject_id}_contradictions.json")
        with open(contradictions_path, 'w', encoding='utf-8') as f:
            json.dump(contradictions, f, indent=2, ensure_ascii=False)
        
        # Save truth inference to JSON file
        truth_path = os.path.join(output_dir, f"{subject_id}_truth.json")
        with open(truth_path, 'w', encoding='utf-8') as f:
            json.dump(truth_inference, f, indent=2, ensure_ascii=False)
        
        return {
            "contradictions": contradictions,
            "truth_inference": truth_inference,
            "contradictions_path": contradictions_path,
            "truth_path": truth_path
        }