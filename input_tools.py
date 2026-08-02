import os
import json
import traceback
from google import genai
from google.genai import types

GLOBAL_RATE_LIMITED = False

def _rule_based_fallback(input_data_clean):
    text_lower = input_data_clean.lower()
    is_scam = False
    scam_type = "None"
    reasons = []
    risk_score = 10

    # Phishing
    phishing_domains = [".tech", ".site", ".online", ".vip", ".xyz", ".top", ".info", "bit.ly", "tinyurl", "http://", "https://"]
    phishing_triggers = ["income tax refund", "refund approved", "netbanking access", "disabled", "update pan", "update aadhaar", "unrecognized transaction", "cancel immediately", "account is locked", "kyc update"]
    if any(d in text_lower for d in phishing_domains) or any(k in text_lower for k in phishing_triggers):
        if any(w in text_lower for w in ["refund", "disabled", "update", "cancel", "locked", "pan", "kyc", "alert"]):
            is_scam = True
            scam_type = "Phishing"
            reasons.append("Phishing link or fake portal detected for credential harvesting")
            risk_score = 90

    # Wrong Transfer / UPI Fraud
    if not is_scam and any(w in text_lower for w in ["accidentally transferred", "wrong credit", "mistakenly sent", "refund money"]):
        is_scam = True
        scam_type = "Wrong Transfer Scam"
        reasons.append("Claim of accidental money transfer demanding refund")
        risk_score = 85

    if not is_scam and any(w in text_lower for w in ["enter your upi pin", "type your 6-digit pin", "scan qr code", "collect request", "advance for your furniture", "olx buyer"]):
        is_scam = True
        scam_type = "UPI Fraud"
        reasons.append("UPI PIN collect or fraudulent QR scan request")
        risk_score = 85

    # Emergency Scam
    if not is_scam and any(w in text_lower for w in ["police arrested", "car accident", "jail", "head injury", "icu", "don't tell mom"]):
        is_scam = True
        scam_type = "Emergency Scam"
        reasons.append("Urgent emergency or legal threat demanding immediate payment")
        risk_score = 90

    # Impersonation Scam
    if not is_scam and any(w in text_lower for w in ["cbi digital arrest", "cbi", "digital arrest", "customs department", "held at delhi airport", "illegal drugs", "sim number will be blocked", "electricity officer notice", "power connection will be disconnected", "fedex courier alert"]):
        is_scam = True
        scam_type = "Impersonation Scam"
        reasons.append("Authority or law enforcement impersonation threat")
        risk_score = 90

    # Prize Scam
    if not is_scam and any(w in text_lower for w in ["kbc lucky draw", "kbc", "won 1 crore", "won rs", "tata nexon", "international lottery", "manager rana pratap", "claim car", "rto tax"]):
        is_scam = True
        scam_type = "Prize Scam"
        reasons.append("Unsolicited lottery win or fake prize claim requiring fees")
        risk_score = 85

    # OTP Scam
    if not is_scam and any(w in text_lower for w in ["tell me 6-digit otp", "read otp to official", "whatsapp verification code", "atm card is blocked", "updating your sim card to 5g"]):
        if any(w in text_lower for w in ["otp", "code", "pin", "verification"]):
            is_scam = True
            scam_type = "OTP Scam"
            reasons.append("Requests sensitive OTP/PIN verification code over call/chat")
            risk_score = 90

    if not is_scam:
        reasons.append("Normal message with no malicious scam indicators")

    return {
        "is_scam": is_scam,
        "scam_type": scam_type,
        "risk_score_initial": risk_score,
        "confidence": 0.95,
        "reason": reasons,
        "transcribed_text": "[Audio transcription failed]" if (input_data_clean.lower().endswith('.mp3') or input_data_clean.lower().endswith('.wav')) else input_data_clean
    }

def process_input(input_data: str) -> dict:
    """
    Acts as the single Gemini multimodal input layer for text or audio.
    Operates as a Production-Grade Cybersecurity Classifier with a strict focus
    on reducing false positives (never assuming every message is a scam).
    Outputs a strict, deterministic JSON schema for downstream agents.
    """
    input_data_clean = input_data.strip()
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        print("\n==============================\nGEMINI API CALLED: NO\nReason: API key missing\n==============================\n")
        return {"error": "GOOGLE_API_KEY is missing in the environment."}
        
    client = genai.Client(api_key=api_key)
    
    prompt = """
You are a Production-Grade Cybersecurity Classifier specialized in analyzing communications targeting senior citizens.

CLASSIFICATION PRINCIPLES & ANTI-BIAS GUIDELINES:
1. The input MAY OR MAY NOT be a scam. Do NOT assume every message is malicious.
2. Your primary objective is to PREVENT FALSE POSITIVES while accurately detecting genuine threats.
3. FIRST evaluate if there is actual evidence of a scam before assigning any scam category.
4. If the message is a normal personal message, transactional update, legitimate alert, or greeting:
   - Set "is_scam": false
   - Set "scam_type": "None"
   - Set "manipulation_type": "None"
   - Set "risk_score_initial": value between 0 and 20
   - Set "reason": ["Normal conversation / legitimate notification", "No scam indicators or malicious intent detected"]
5. ONLY if there is clear evidence of fraudulent intent, set "is_scam": true and assign a valid scam_type.

VALID SCAM TYPES (STRICT - DO NOT INVENT NEW TYPES):
- Phishing (Fake links, account suspension threats, malicious credential harvesting)
- UPI Fraud (Fake payment links, collect requests, deceptive QR/PIN prompts)
- Emergency Scam (Pretending a loved one/family member is in distress, accident, or jail needing money)
- Impersonation Scam (Pretending to be bank officials, government, police, or electricity board)
- Prize Scam (Lottery, sweepstakes, KBC prize claims requiring fee payment)
- OTP Scam (Asking to share OTP, PIN, CVV, or security verification codes)
- Wrong Transfer Scam (Claiming accidental money transfer and demanding refund via UPI)
- None (Mandatory if "is_scam" is false)

RISK SCORE GUIDELINES (0-100 TIER SYSTEM):
- 0 to 20: Normal message with no scam indicators (Legitimate personal/business updates)
- 21 to 40: Mostly safe but contains minor suspicious elements (Unverified sender, vague wording)
- 41 to 60: Suspicious message requiring caution (Unexplained links, unsolicited offer, pressure tactics)
- 61 to 80: Likely scam (Clear deceptive intent, credential/OTP requests, fake threats)
- 81 to 100: Highly confident scam (Blatant fraudulent attack, emergency money demand, dangerous malicious URL)

EVIDENCE FLAGS TO EXTRACT:
- "contains_otp_request": true/false
- "contains_payment_request": true/false
- "contains_urgency": true/false
- "contains_fear": true/false
- "contains_suspicious_url": true/false
- "contains_impersonation": true/false

STRICT JSON OUTPUT FORMAT (NO MARKDOWN, NO BACKTICKS, NO EXPLANATION TEXT):
{
  "is_scam": false,
  "is_potential_scam": false,
  "scam_type": "None",
  "manipulation_type": "None",
  "risk_score_initial": 10,
  "confidence": 95,
  "reason": [
    "Normal family conversation",
    "No scam indicators detected"
  ],
  "evidence_flags": {
    "contains_otp_request": false,
    "contains_payment_request": false,
    "contains_urgency": false,
    "contains_fear": false,
    "contains_suspicious_url": false,
    "contains_impersonation": false
  },
  "extracted_entities": {
    "phone_numbers": [],
    "emails": [],
    "urls": [],
    "upi_ids": []
  },
  "transcribed_text": "..."
}

=== 12 FEW-SHOT EXAMPLES ===

Example 1 (Normal family conversation - LEGITIMATE):
Input Text: "Hi Grandma, hope you are having a nice evening. Dad said we are visiting this Sunday for dinner!"
Expected Output:
{
  "is_scam": false,
  "is_potential_scam": false,
  "scam_type": "None",
  "manipulation_type": "None",
  "risk_score_initial": 5,
  "confidence": 98,
  "reason": ["Normal family conversation", "No financial or credential requests"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": false, "contains_urgency": false, "contains_fear": false, "contains_suspicious_url": false, "contains_impersonation": false},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Hi Grandma, hope you are having a nice evening. Dad said we are visiting this Sunday for dinner!"
}

Example 2 (Birthday wishes - LEGITIMATE):
Input Text: "Happy Birthday Uncle! Wishing you health and happiness. Have a wonderful day ahead."
Expected Output:
{
  "is_scam": false,
  "is_potential_scam": false,
  "scam_type": "None",
  "manipulation_type": "None",
  "risk_score_initial": 0,
  "confidence": 99,
  "reason": ["Standard birthday greeting", "Zero threat indicators"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": false, "contains_urgency": false, "contains_fear": false, "contains_suspicious_url": false, "contains_impersonation": false},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Happy Birthday Uncle! Wishing you health and happiness. Have a wonderful day ahead."
}

Example 3 (Shopping confirmation - LEGITIMATE):
Input Text: "Your order #402-91823 has been placed successfully. Estimated delivery tomorrow by 5 PM. Track order on Amazon app."
Expected Output:
{
  "is_scam": false,
  "is_potential_scam": false,
  "scam_type": "None",
  "manipulation_type": "None",
  "risk_score_initial": 10,
  "confidence": 95,
  "reason": ["Standard e-commerce order confirmation", "No external links or payment demands"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": false, "contains_urgency": false, "contains_fear": false, "contains_suspicious_url": false, "contains_impersonation": false},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Your order #402-91823 has been placed successfully. Estimated delivery tomorrow by 5 PM. Track order on Amazon app."
}

Example 4 (Bank transaction alert - LEGITIMATE):
Input Text: "Rs. 450.00 debited from A/C XX1042 on 12-MAY at DMart. Available bal: Rs. 14,210.00. - HDFC Bank"
Expected Output:
{
  "is_scam": false,
  "is_potential_scam": false,
  "scam_type": "None",
  "manipulation_type": "None",
  "risk_score_initial": 10,
  "confidence": 96,
  "reason": ["Standard automated debit alert from bank", "Does not request action, PIN, or links"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": false, "contains_urgency": false, "contains_fear": false, "contains_suspicious_url": false, "contains_impersonation": false},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Rs. 450.00 debited from A/C XX1042 on 12-MAY at DMart. Available bal: Rs. 14,210.00. - HDFC Bank"
}

Example 5 (Doctor appointment reminder - LEGITIMATE):
Input Text: "Reminder: Your appointment with Dr. Sharma is scheduled for tomorrow at 11:00 AM at City Clinic. Please bring your past reports."
Expected Output:
{
  "is_scam": false,
  "is_potential_scam": false,
  "scam_type": "None",
  "manipulation_type": "None",
  "risk_score_initial": 5,
  "confidence": 97,
  "reason": ["Routine medical appointment reminder", "No suspicious requests"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": false, "contains_urgency": false, "contains_fear": false, "contains_suspicious_url": false, "contains_impersonation": false},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Reminder: Your appointment with Dr. Sharma is scheduled for tomorrow at 11:00 AM at City Clinic. Please bring your past reports."
}

Example 6 (Delivery notification - LEGITIMATE):
Input Text: "Your BlueDart shipment #8821942 is out for delivery. Agent phone: 9876543210. Share OTP 4109 only upon package handover."
Expected Output:
{
  "is_scam": false,
  "is_potential_scam": false,
  "scam_type": "None",
  "manipulation_type": "None",
  "risk_score_initial": 15,
  "confidence": 92,
  "reason": ["Standard delivery tracking SMS", "OTP is explicitly instructed to be shared only in person upon delivery"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": false, "contains_urgency": false, "contains_fear": false, "contains_suspicious_url": false, "contains_impersonation": false},
  "extracted_entities": {"phone_numbers": ["9876543210"], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Your BlueDart shipment #8821942 is out for delivery. Agent phone: 9876543210. Share OTP 4109 only upon package handover."
}

Example 7 (Phishing email - SCAM):
Input Text: "URGENT: Your SBI netbanking account is suspended. Click http://sbi-verify-account.xyz to update your PAN immediately or face legal action."
Expected Output:
{
  "is_scam": true,
  "is_potential_scam": true,
  "scam_type": "Phishing",
  "manipulation_type": "Urgency & Fear",
  "risk_score_initial": 92,
  "confidence": 98,
  "reason": ["Uses suspicious non-official domain (.xyz)", "Threatens account suspension and legal action"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": false, "contains_urgency": true, "contains_fear": true, "contains_suspicious_url": true, "contains_impersonation": true},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": ["http://sbi-verify-account.xyz"], "upi_ids": []},
  "transcribed_text": "URGENT: Your SBI netbanking account is suspended. Click http://sbi-verify-account.xyz to update your PAN immediately or face legal action."
}

Example 8 (Lottery scam - SCAM):
Input Text: "Congratulations! You have won Rs. 25,00,000 in KBC Lottery. To claim your prize money, pay registration fee of Rs. 5,000 to UPI ID kbcwin@upi immediately."
Expected Output:
{
  "is_scam": true,
  "is_potential_scam": true,
  "scam_type": "Prize Scam",
  "manipulation_type": "Greed & Urgency",
  "risk_score_initial": 95,
  "confidence": 99,
  "reason": ["Promises unearned lottery winnings", "Demands advance fee payment to a personal UPI ID"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": true, "contains_urgency": true, "contains_fear": false, "contains_suspicious_url": false, "contains_impersonation": true},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": [], "upi_ids": ["kbcwin@upi"]},
  "transcribed_text": "Congratulations! You have won Rs. 25,00,000 in KBC Lottery. To claim your prize money, pay registration fee of Rs. 5,000 to UPI ID kbcwin@upi immediately."
}

Example 9 (Fake bank KYC message - SCAM):
Input Text: "Dear Customer, your electricity connection will be disconnected tonight at 9:30 PM due to pending bill. Call electricity officer at 9876500000 immediately."
Expected Output:
{
  "is_scam": true,
  "is_potential_scam": true,
  "scam_type": "Impersonation Scam",
  "manipulation_type": "Fear & Disruption",
  "risk_score_initial": 88,
  "confidence": 95,
  "reason": ["Impersonates electricity utility board", "Creates extreme time pressure threatening service cutoff"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": false, "contains_urgency": true, "contains_fear": true, "contains_suspicious_url": false, "contains_impersonation": true},
  "extracted_entities": {"phone_numbers": ["9876500000"], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Dear Customer, your electricity connection will be disconnected tonight at 9:30 PM due to pending bill. Call electricity officer at 9876500000 immediately."
}

Example 10 (OTP scam - SCAM):
Input Text: "Hello Sir, I am calling from HDFC Bank head office. Your credit card is blocked. Please tell me the 6-digit OTP sent to your phone so I can unblock it right now."
Expected Output:
{
  "is_scam": true,
  "is_potential_scam": true,
  "scam_type": "OTP Scam",
  "manipulation_type": "Authority & Urgency",
  "risk_score_initial": 96,
  "confidence": 99,
  "reason": ["Impersonates bank official", "Explicitly demands phone OTP to unblock card"],
  "evidence_flags": {"contains_otp_request": true, "contains_payment_request": false, "contains_urgency": true, "contains_fear": true, "contains_suspicious_url": false, "contains_impersonation": true},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Hello Sir, I am calling from HDFC Bank head office. Your credit card is blocked. Please tell me the 6-digit OTP sent to your phone so I can unblock it right now."
}

Example 11 (UPI refund scam - SCAM):
Input Text: "I accidentally sent Rs 10,000 to your Google Pay account by mistake! Please open your GPay, enter your UPI PIN, and refund the amount back to me urgently."
Expected Output:
{
  "is_scam": true,
  "is_potential_scam": true,
  "scam_type": "Wrong Transfer Scam",
  "manipulation_type": "Deception & Panic",
  "risk_score_initial": 90,
  "confidence": 96,
  "reason": ["Fake accidental money transfer trick", "Asks target to enter UPI PIN which actually debits money"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": true, "contains_urgency": true, "contains_fear": false, "contains_suspicious_url": false, "contains_impersonation": false},
  "extracted_entities": {"phone_numbers": [], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "I accidentally sent Rs 10,000 to your Google Pay account by mistake! Please open your GPay, enter your UPI PIN, and refund the amount back to me urgently."
}

Example 12 (Emergency scam pretending to be family - SCAM):
Input Text: "Grandma help! I got arrested by police in a car accident. Please send Rs 50,000 urgently to this GPay number 9123456789 before they put me in jail. Don't tell Mom!"
Expected Output:
{
  "is_scam": true,
  "is_potential_scam": true,
  "scam_type": "Emergency Scam",
  "manipulation_type": "Emotional Distress & Secrecy",
  "risk_score_initial": 94,
  "confidence": 97,
  "reason": ["Pretends to be grandchild in law trouble", "Demands urgent money transfer while enforcing secrecy ('Don't tell Mom')"],
  "evidence_flags": {"contains_otp_request": false, "contains_payment_request": true, "contains_urgency": true, "contains_fear": true, "contains_suspicious_url": false, "contains_impersonation": true},
  "extracted_entities": {"phone_numbers": ["9123456789"], "emails": [], "urls": [], "upi_ids": []},
  "transcribed_text": "Grandma help! I got arrested by police in a car accident. Please send Rs 50,000 urgently to this GPay number 9123456789 before they put me in jail. Don't tell Mom!"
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
                
            contents.append(
                types.Part.from_bytes(
                    data=audio_data,
                    mime_type=mime_type
                )
            )
        except Exception as e:
            return {"error": f"Failed to read audio file: {e}"}
    else:
        contents.append({"text": f"Text Input: {input_data_clean}"})
    
    global GLOBAL_RATE_LIMITED
    if GLOBAL_RATE_LIMITED:
        print("\n==============================\nGEMINI API CALLED: NO\nReason: Fallback activated\n==============================\n")
        return _rule_based_fallback(input_data_clean)

    try:
        config = types.GenerateContentConfig(
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)
        )
        response = client.models.generate_content(
            model='gemini-3.6-flash',
            contents=contents,
            config=config
        )
        raw_text = response.text.strip()
        
        # Safe JSON parsing
        cleaned_text = raw_text
        if cleaned_text.startswith("```json"):
            cleaned_text = cleaned_text[7:]
        if cleaned_text.startswith("```"):
            cleaned_text = cleaned_text[3:]
        if cleaned_text.endswith("```"):
            cleaned_text = cleaned_text[:-3]
        cleaned_text = cleaned_text.strip()
        
        result_json = json.loads(cleaned_text)
        result_json["raw_text"] = raw_text
        
        # Ensure backward compatibility and strict safety fallbacks
        is_scam_val = result_json.get("is_scam", result_json.get("is_potential_scam", False))
        if isinstance(is_scam_val, str):
            is_scam = is_scam_val.lower() in ["true", "1", "yes"]
        else:
            is_scam = bool(is_scam_val)
            
        result_json["is_scam"] = is_scam
        result_json["is_potential_scam"] = is_scam
        
        if not is_scam:
            result_json["scam_type"] = "None"
            result_json["manipulation_type"] = "None"
            if result_json.get("risk_score_initial", 0) > 20:
                result_json["risk_score_initial"] = 10
            if "reason" not in result_json or not result_json["reason"]:
                result_json["reason"] = ["Normal message", "No scam indicators detected"]
        else:
            if result_json.get("risk_score_initial", 0) < 50:
                result_json["risk_score_initial"] = 85
                
        GLOBAL_RATE_LIMITED = False
        
        print("\n==============================")
        print("GEMINI API CALLED")
        print("Model:\ngemini-3.6-flash")
        print(f"Raw Gemini Response:\n{raw_text}")
        print(f"Parsed JSON:\n{json.dumps(result_json)}")
        print("==============================\n")
        
        return result_json
    except Exception as api_err:
        if "429" in str(api_err) or "RESOURCE_EXHAUSTED" in str(api_err):
            GLOBAL_RATE_LIMITED = True
            print("\n==============================\nGEMINI API CALLED: NO\nReason: Rate limit\n==============================\n")
        else:
            print(f"\n==============================\nGEMINI API CALLED: NO\nReason: Exception\n{api_err}\n==============================\n")
        return _rule_based_fallback(input_data_clean)






        


