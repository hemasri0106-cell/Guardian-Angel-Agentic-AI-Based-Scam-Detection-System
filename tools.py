import re
import os
import requests
import base64

def analyze_patterns(message: str) -> dict:
    """Pure Python rule-based pattern analysis."""
    message_lower = message.lower()
    
    otp_keywords = ["otp", "one time password", "verification code", "security code", "share code"]
    urgency_keywords = ["urgent", "immediately", "right now", "blocked", "suspend", "legal action", "final warning"]
    link_keywords = ["http", "https", ".xyz", "bit.ly", ".ru"]
    
    otp_detected = any(kw in message_lower for kw in otp_keywords)
    urgency_detected = any(kw in message_lower for kw in urgency_keywords)
    link_detected = any(kw in message_lower for kw in link_keywords)
    numeric_pattern_detected = bool(re.search(r'\d{5,}', message))
    
    score = 0
    if otp_detected: score += 25
    if urgency_detected: score += 25
    if link_detected: score += 25
    if numeric_pattern_detected: score += 25
    
    return {
        "pattern_score": min(score, 100),
        "pattern_flags": {
            "otp_detected": otp_detected,
            "urgency_detected": urgency_detected,
            "link_detected": link_detected,
            "numeric_pattern_detected": numeric_pattern_detected
        }
    }

def calculate_risk_score(risk_score_initial: int, pattern_score: int, memory_score: int) -> dict:
    """Deterministic calculation of final risk score blending initial, pattern, and memory."""
    try:
        r_score = int(risk_score_initial)
    except (ValueError, TypeError):
        r_score = 0
        
    try:
        p_score = int(pattern_score)
    except (ValueError, TypeError):
        p_score = 0
        
    try:
        m_score = int(memory_score)
    except (ValueError, TypeError):
        m_score = 0
        
    # Apply new formula: 0.6*initial + 0.2*pattern + 0.2*memory
    score = int(round((0.6 * r_score) + (0.2 * p_score) + (0.2 * m_score)))
        
    # Add safety override
    if r_score >= 85:
        score = max(score, r_score)
        
    # Recalculate risk level
    if score >= 85:
        level = "Critical"
    elif score >= 60:
        level = "High"
    elif score >= 30:
        level = "Medium"
    else:
        level = "Low"
        
    return {
        "risk_score_final": score,
        "risk_level": level
    }

def generate_tts_alert(risk_level: str, warning_message: str) -> dict:
    """Generates a spoken warning using Sarvam TTS API for High/Critical risk."""
    if risk_level not in ["Critical", "High"]:
        return {"tts_generated": False, "tts_file": None}

    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        print("Warning: SARVAM_API_KEY not found in environment. Skipping TTS generation.")
        return {"tts_generated": False, "tts_file": None}

    url = "https://api.sarvam.ai/text-to-speech"
    headers = {
        "api-subscription-key": api_key,
        "Content-Type": "application/json"
    }
    
    # We use 'amit' speaker with standard settings verified to work
    payload = {
        "inputs": [warning_message],
        "target_language_code": "en-IN",
        "speaker": "amit",
        "pace": 1.0,
        "speech_sample_rate": 8000,
        "enable_preprocessing": True,
        "model": "bulbul:v3"
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if "audios" in data and len(data["audios"]) > 0:
                audio_bytes = base64.b64decode(data["audios"][0])
                file_path = "alert_output.mp3"
                # Overwrite the file cleanly
                with open(file_path, "wb") as f:
                    f.write(audio_bytes)
                return {"tts_generated": True, "tts_file": file_path}
            else:
                print("TTS failed: Missing 'audios' in successful response.")
        else:
            print(f"TTS API Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"TTS Exception occurred: {e}")

    return {"tts_generated": False, "tts_file": None}

def generate_communication(risk_level: str) -> dict:
    """Deterministic predefined templates based on risk level, now with TTS support."""
    if risk_level == "Critical":
        output = {
            "warning_message": "Warning. This is extremely dangerous and a known scam! Do not reply, click any links, or send money. We are taking action to protect your accounts.",
            "recommended_action": "Immediately block the contact and call your bank to secure your accounts.",
            "alert_family": True
        }
    elif risk_level == "High":
        output = {
            "warning_message": "Warning. This message is very suspicious and likely a scam trying to steal your information.",
            "recommended_action": "Do not reply or click any links. Delete this message.",
            "alert_family": True
        }
    elif risk_level == "Medium":
        output = {
            "warning_message": "Please be careful with this message. It has some red flags that scammers often use.",
            "recommended_action": "Ignore the message for now and wait for me to look at it with you.",
            "alert_family": False
        }
    else:
        output = {
            "warning_message": "This message looks generally okay, but always stay cautious with unexpected links or attachments.",
            "recommended_action": "You can read it, but don't share personal passwords or codes.",
            "alert_family": False
        }
        
    # Append TTS output if generated
    tts_result = generate_tts_alert(risk_level, output["warning_message"])
    output.update(tts_result)
    
    return output
