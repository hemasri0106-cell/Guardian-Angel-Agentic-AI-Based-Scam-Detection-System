import requests
import json
import sys

message = "Dear Customer, your NetBanking access is disabled. Update PAN card urgently at http://bit.ly/hdfcbank_verify to restore services."
url = "http://localhost:8000/analyze"

print("====================================================")
print("TRACE THE COMPLETE PIPELINE")
print("====================================================\n")

print("1. Request received by FastAPI")
print(f"POST {url}")
print(f"Payload: {json.dumps({'message': message})}\n")

try:
    response = requests.post(url, json={"message": message})
    result = response.json()
    
    print("2. Exact text passed into run_scam_analysis()")
    print(f"\"{message}\"\n")
    
    # Gemini raw response is hidden behind the API, but we can show the parsed JSON
    print("3. Gemini raw response")
    print("(Handled internally by input_tools.py via Google GenAI API)\n")
    
    print("4. Parsed JSON (InputAgent / Scam Detection)")
    print(json.dumps(result.get("scam_detection", {}), indent=2))
    print("\n")
    
    print("5. PatternAnalysis output")
    print(json.dumps(result.get("pattern_analysis", {}), indent=2))
    print("\n")
    
    print("6. MemoryAgent output")
    print(json.dumps(result.get("memory_context", {}), indent=2))
    print("\n")
    
    print("7. RiskAssessor output")
    print(json.dumps(result.get("risk_assessment", {}), indent=2))
    print("\n")
    
    print("8. Final JSON returned by FastAPI")
    print(json.dumps(result, indent=2))
    print("\n")
    
    print("9. JSON received by React")
    print(json.dumps(result, indent=2))
    print("\n")
    
    print("10. Values React uses to decide whether the message is a threat")
    is_scam = result.get("scam_detection", {}).get("is_scam")
    risk_score = result.get("risk_assessment", {}).get("risk_score_final")
    print(f"Condition: result.scam_detection?.is_scam")
    print(f"Evaluates to: {is_scam}")
    if is_scam:
        print("UI Render: <ShieldAlert /> Threat Detected")
    else:
        print("UI Render: <Shield /> Safe Message")
    
    print(f"\nRisk Score Final: {risk_score}")
        
except Exception as e:
    print(f"Error connecting to backend: {e}")
