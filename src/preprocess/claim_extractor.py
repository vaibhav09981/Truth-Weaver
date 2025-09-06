import os
import json
import openai

class ClaimExtractor:
    """Extract claims from transcripts using OpenAI's GPT model"""
    
    def __init__(self, api_key=None):
        """Initialize the claim extractor"""
        if api_key:
            openai.api_key = api_key
        elif os.getenv("OPENAI_API_KEY"):
            openai.api_key = os.getenv("OPENAI_API_KEY")
        else:
            raise ValueError("OpenAI API key is required")
    
    def extract_claims(self, transcript_text):
        """Extract claims from a transcript using GPT"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert at extracting factual claims from text. "
                                          "Extract all specific factual claims from the provided transcript. "
                                          "Return ONLY a JSON array of claim objects with the format: "
                                          "[{\"claim\": \"The factual claim statement\", "
                                          "\"confidence\": 0.XX}]. "
                                          "Confidence should be between 0.1 and 1.0 based on how clearly "
                                          "and directly the claim was stated in the text."},
                    {"role": "user", "content": transcript_text}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            # Extract the JSON content from the response
            content = response.choices[0].message.content
            
            # Parse the JSON string into a Python object
            try:
                claims = json.loads(content)
                return claims
            except json.JSONDecodeError:
                # If the response isn't valid JSON, try to extract JSON from the text
                import re
                json_match = re.search(r'\[\s*{.*}\s*\]', content, re.DOTALL)
                if json_match:
                    try:
                        claims = json.loads(json_match.group(0))
                        return claims
                    except json.JSONDecodeError:
                        pass
                
                # If all else fails, return an empty list
                return []
                
        except Exception as e:
            print(f"Error extracting claims: {str(e)}")
            return []
    
    def process_transcript_file(self, transcript_path, output_path=None):
        """Process a transcript file and extract claims"""
        # Read the transcript file
        with open(transcript_path, 'r', encoding='utf-8') as f:
            transcript_text = f.read()
        
        # Extract claims
        claims = self.extract_claims(transcript_text)
        
        # Determine output path if not provided
        if output_path is None:
            base_path = os.path.splitext(transcript_path)[0]
            output_path = f"{base_path}_claims.json"
        
        # Save claims to JSON file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(claims, f, indent=2, ensure_ascii=False)
        
        return claims, output_path