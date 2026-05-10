import os
import json
import traceback
from google import genai

def process_input(input_data: str) -> dict:
    """
    Acts as the single Gemini multimodal input layer for text or audio.
    Outputs the STRICT JSON schema for Scam Detection.
    """
    input_data_clean = input_data.strip()
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        return {"error": "GOOGLE_API_KEY is missing in the environment."}
        
    client = genai.Client(api_key=api_key)
    
    prompt = """
You are an expert scam detection AI. Analyze the following input targeting a senior citizen. 
The input may be in any language, including English, Hindi (Devanagari script), Kannada, or Code-mixed text (Hindi-English / Kannada-English).

Instructions:
1. Detect scam patterns regardless of the language used.
2. Do NOT translate the text unless necessary for your internal understanding.
3. Preserve the original script in the "transcribed_text" field exactly as spoken or written.
4. Extract entities (phone numbers, emails, URLs, UPI IDs) even if they are embedded within non-English text or use Indian formats.
5. If the given text is not a scam, set "is_potential_scam" to false and provide a brief explanation in the "scam_type" field.

Your output MUST BE STRICTLY VALID JSON ONLY. NO markdown formatting. NO backticks. NO explanations.

You MUST use EXACTLY this JSON schema:
{
  "is_potential_scam": true,
  "risk_score_initial": 85,
  "scam_type": "...",
  "manipulation_type": "...",
  "confidence": 90,
  "transcribed_text": "...",
  "extracted_entities": {
      "phone_numbers": [],
      "emails": [],
      "urls": [],
      "upi_ids": []
  }
}
"""
    
    contents = [{"text": prompt}]
    
    if input_data_clean.lower().endswith('.wav') or input_data_clean.lower().endswith('.mp3'):
        if not os.path.exists(input_data_clean):
            return {"error": f"Audio file not found at '{input_data_clean}'"}
            
        mime_type = "audio/mpeg" if input_data_clean.lower().endswith('.mp3') else "audio/wav"
        try:
            with open(input_data_clean, 'rb') as f:
                audio_data = f.read()
                
            contents.append({
                "inline_data": {
                    "mime_type": mime_type,
                    "data": audio_data
                }
            })
        except Exception as e:
            return {"error": f"Failed to read audio file: {e}"}
    else:
        contents.append({"text": f"Text Input: {input_data_clean}"})
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=contents
        )
        raw_text = response.text.strip()
        
        # Safe JSON parsing
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
        raw_text = raw_text.strip()
        
        result_json = json.loads(raw_text)
        return result_json
        
    except json.JSONDecodeError as e:
        return {"error": "Failed to parse JSON from Gemini", "raw": getattr(response, 'text', '')}
    except Exception as e:
        return {"error": f"Gemini API Exception: {str(e)}", "trace": traceback.format_exc()}
