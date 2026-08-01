import re
import os
import requests
import base64

def analyze_patterns(message: str) -> dict:
    """Pure Python rule-based pattern analysis with precision detection for Indian cyber scams and legitimate message guards."""
    message_lower = message.lower()
    
    # 1. Legitimate context guard check
    legit_indicators = [
        "out for delivery", "delivered!", "return pickup scheduled", "item dispatched",
        "appointment with dr", "follow-up checkup", "lab report ready", "monthly statement",
        "successful login recorded", "meeting reminder", "festival wishes", "birthday wishes",
        "college notice", "office email", "food delivery", "zomato", "swiggy", "amazon order"
    ]
    is_likely_legit = any(kw in message_lower for kw in legit_indicators)
    
    # 2. Specific Scam Pattern Detectors
    phishing_domains = [".tech", ".site", ".online", ".vip", ".xyz", ".top", ".info", "bit.ly", "tinyurl", "http://", "https://"]
    phishing_keywords = ["income tax refund", "refund approved", "netbanking access", "disabled", "update pan", "update aadhaar", "unrecognized transaction", "cancel immediately", "account is locked", "kyc update"]
    
    phishing_detected = any(d in message_lower for d in phishing_domains) or any(k in message_lower for k in phishing_keywords)
    
    threat_keywords = [
        "police arrested", "cbi", "digital arrest", "jail", "car accident", "head injury",
        "sim blocked", "power disconnected", "electricity officer", "customs department",
        "illegal drugs", "seized at mumbai", "held at delhi airport", "don't tell mom"
    ]
    threat_detected = any(k in message_lower for k in threat_keywords)
    
    upi_keywords = [
        "accidentally transferred", "gpay", "phonepe", "paytm", "upi pin", "enter your upi pin",
        "6-digit pin", "scan qr", "collect request", "refund money", "advance for your furniture"
    ]
    upi_detected = any(k in message_lower for k in upi_keywords)
    
    otp_keywords = [
        "tell me 6-digit otp", "share otp", "read otp to official", "whatsapp verification code",
        "atm card is blocked", "updating your sim card to 5g"
    ]
    otp_detected = any(k in message_lower for k in otp_keywords)
    
    prize_keywords = [
        "kbc lucky draw", "won 1 crore", "won rs", "tata nexon", "international lottery",
        "manager rana pratap", "claim car", "rto tax", "pending cash prize"
    ]
    prize_detected = any(k in message_lower for k in prize_keywords)
    
    wrong_transfer_detected = "accidentally transferred" in message_lower or "wrong credit" in message_lower or "mistakenly sent" in message_lower
    
    score = 0
    if phishing_detected: score += 40
    if threat_detected: score += 45
    if upi_detected: score += 40
    if otp_detected: score += 45
    if prize_detected: score += 40
    if wrong_transfer_detected: score += 40
    
    # If legitimate indicators present and no strong scam patterns triggered, cap score at 10
    if is_likely_legit and not (threat_detected or otp_detected or wrong_transfer_detected or prize_detected):
        score = min(score, 10)
        
    return {
        "pattern_score": min(score, 100),
        "pattern_flags": {
            "phishing_detected": phishing_detected,
            "threat_detected": threat_detected,
            "upi_detected": upi_detected,
            "otp_detected": otp_detected,
            "prize_detected": prize_detected,
            "wrong_transfer_detected": wrong_transfer_detected,
            "is_likely_legit": is_likely_legit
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
        
    # Apply blend formula: 0.6*initial + 0.25*pattern + 0.15*memory
    score = int(round((0.6 * r_score) + (0.25 * p_score) + (0.15 * m_score)))
        
    # Safety overrides for high confidence indicators
    if r_score >= 85:
        score = max(score, r_score)
    if p_score >= 80:
        score = max(score, p_score)
        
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
