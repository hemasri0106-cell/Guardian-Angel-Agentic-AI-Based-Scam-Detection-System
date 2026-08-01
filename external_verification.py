import os
import re
import requests

def extract_entities(text):
    phones = re.findall(r'\+?\d{10,15}', text)
    emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    urls = re.findall(r'https?://[^\s]+', text)
    return phones, emails, urls

def check_phone(phone):
    api_key = os.getenv("NUMLOOKUP_API_KEY")
    result = {"phone": phone, "risk_contribution": 0}
    if not api_key:
        print("\nExternal Verification\n\nPhone Verification:\nSkipped (NumLookup missing API key)\n")
        return result
    
    url = f"https://api.numlookupapi.com/v1/validate/{phone}?apikey={api_key}"
    try:
        resp = requests.get(url, timeout=1)
        if resp.status_code == 200:
            data = resp.json()
            line_type = data.get("line_type", "")
            carrier = data.get("carrier", "")
            country_code = data.get("country_code", "")
            
            result["line_type"] = line_type
            result["carrier"] = carrier
            result["country"] = country_code
            
            if line_type and line_type.upper() == "VOIP":
                result["risk_contribution"] += 20
            # Assuming country mismatch means not IN (India) for this context
            if country_code and country_code.upper() != "IN":
                result["risk_contribution"] += 15
                
            result["suspicious"] = result["risk_contribution"] > 0
        elif resp.status_code in [401, 403]:
            print("\nExternal Verification\n\nPhone Verification:\nSkipped (NumLookup invalid API key)\n")
        elif resp.status_code == 429:
            print("\nExternal Verification\n\nPhone Verification:\nSkipped (NumLookup quota exceeded)\n")
        else:
            print(f"\nExternal Verification\n\nPhone Verification:\nSkipped (NumLookup HTTP error)\n")
    except requests.exceptions.Timeout:
        print("\nExternal Verification\n\nPhone Verification:\nSkipped (NumLookup timeout)\n")
    except Exception as e:
        print("\nExternal Verification\n\nPhone Verification:\nSkipped (NumLookup API error)\n")
    return result

def check_email(email):
    api_key = os.getenv("ZEROBOUNCE_API_KEY")
    result = {"email": email, "risk_contribution": 0}
    if not api_key: return result
    
    url = f"https://api.zerobounce.net/v2/validate"
    params = {"api_key": api_key, "email": email}
    try:
        resp = requests.get(url, params=params, timeout=1)
        if resp.status_code == 200:
            data = resp.json()
            status = data.get("status", "")
            result["status"] = status
            
            if status == "disposable":
                result["risk_contribution"] += 25
            elif status == "invalid":
                result["risk_contribution"] += 30
    except Exception as e:
        print(f"ZeroBounce API Error: {e}")
    return result

def check_url(url_str):
    api_key = os.getenv("GOOGLE_API_KEY") # Safe Browsing uses GOOGLE_API_KEY typically, or a specific one. We will use GOOGLE_API_KEY
    if not api_key:
        api_key = os.getenv("GOOGLE_SAFE_BROWSING_API_KEY")
        
    result = {"url": url_str, "risk_contribution": 0, "is_malicious": False, "threat_type": None}
    if not api_key: return result
    
    api_url = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={api_key}"
    payload = {
        "client": {
            "clientId": "guardian-angel",
            "clientVersion": "1.0.0"
        },
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [
                {"url": url_str}
            ]
        }
    }
    
    try:
        resp = requests.post(api_url, json=payload, timeout=1)
        if resp.status_code == 200:
            data = resp.json()
            matches = data.get("matches", [])
            if matches:
                result["is_malicious"] = True
                result["risk_contribution"] += 40
                threat_types = list(set([m.get("threatType") for m in matches]))
                result["threat_type"] = ", ".join(threat_types)
    except Exception as e:
        print(f"Google Safe Browsing API Error: {e}")
    return result

def run_external_verification(message):
    phones, emails, urls = extract_entities(message)
    
    output = {
        "phone_check": {},
        "email_check": {},
        "url_check": {}
    }
    total_added_risk = 0
    
    if phones:
        # Check first phone for simplicity or all
        phone_res = check_phone(phones[0])
        total_added_risk += phone_res.get("risk_contribution", 0)
        output["phone_check"] = phone_res
        
    if emails:
        email_res = check_email(emails[0])
        total_added_risk += email_res.get("risk_contribution", 0)
        output["email_check"] = email_res
        
    if urls:
        url_res = check_url(urls[0])
        total_added_risk += url_res.get("risk_contribution", 0)
        output["url_check"] = url_res
        
    return output, total_added_risk
