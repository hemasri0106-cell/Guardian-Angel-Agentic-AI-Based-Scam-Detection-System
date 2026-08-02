import requests
import json
import sys

message = "Dear Customer, your NetBanking access is disabled. Update PAN card urgently at http://bit.ly/hdfcbank_verify to restore services."

print("1. Request received by FastAPI: Sending POST to /analyze")
try:
    response = requests.post("http://localhost:8000/analyze", json={"message": message})
    if response.status_code != 200:
        print(f"API Error: {response.text}")
        sys.exit(1)
    
    result = response.json()
    
    print("\n4. Parsed JSON from input_processing:")
    print(json.dumps(result.get("input_processing", {}), indent=2))
    
    print("\n5. PatternAnalysis output:")
    print(json.dumps(result.get("pattern_analysis", {}), indent=2))
    
    print("\n6. MemoryAgent output:")
    print(json.dumps(result.get("memory_context", {}), indent=2))
    
    print("\n7. RiskAssessor output:")
    print(json.dumps(result.get("risk_assessment", {}), indent=2))
    
    print("\n8. Final JSON returned by FastAPI:")
    print(json.dumps(result, indent=2))
    
    print("\n10. Values React uses to decide whether the message is a threat:")
    is_scam = result.get("scam_detection", {}).get("is_scam")
    print(f"result.scam_detection?.is_scam = {is_scam}")
    
except Exception as e:
    print(f"Error: {e}")
