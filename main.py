import json
import sys

# Windows console fix for multiprocessing / stdout Unicode printing
if sys.stdout and getattr(sys.stdout, 'encoding', '').lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

from agents import input_agent, pattern_analysis_agent, memory_agent, risk_assessor_agent, senior_communication_action_agent
from external_verification import run_external_verification

def run_scam_analysis(input_data):
    print("--- STEP 0 & 1: InputAgent (Gemini Multimodal Preprocessing & Scam Detection) ---")
    input_result = input_agent.execute(input_data)
    
    if "error" in input_result:
        print(f"Error in InputAgent: {input_result['error']}")
        return {"error": input_result["error"]}
        
    message = input_result.get("transcribed_text", "")
    print(f"Processed Message for Analysis: '{message}'")
    
    detect_output = input_result
    risk_score_initial = int(detect_output.get("risk_score_initial", 0))
    scam_type_detected = detect_output.get("scam_type", "None")
    
    print("\n--- STEP 2: PatternAnalysisAgent (Deterministic) ---")
    # 2. PatternAnalysisAgent
    pattern_result = pattern_analysis_agent.execute(message)
    pattern_score = pattern_result.get("pattern_score", 0)
    
    print("\n--- STEP 3: MemoryAgent (Deterministic SQLite) ---")
    # 3. MemoryAgent
    memory_result = memory_agent.execute(message, scam_type_detected, risk_score_initial)
    memory_score = memory_result.get("memory_score", 0)
    
    print("\n--- STEP 4: RiskAssessorAgent (Deterministic) ---")
    # 4. RiskAssessorAgent
    risk_result = risk_assessor_agent.execute(risk_score_initial, pattern_score, memory_score)
    risk_level = risk_result.get("risk_level", "Unknown")

    print("\n--- STEP 5: SeniorCommunicationActionAgent (Deterministic) ---")
    # 5. SeniorCommunicationActionAgent
    action_result = senior_communication_action_agent.execute(risk_level)
    
    # --- EXTERNAL VERIFICATION LAYER ---
    print("\n--- STEP 6: External Verification Layer ---")
    is_potential_scam = detect_output.get("is_potential_scam", scam_type_detected not in ["None", "Unknown", ""])
    external_verification_result = None
    
    if risk_score_initial >= 80 and is_potential_scam:
        print("Trigger conditions met. Running External Verification...")
        external_verification_result, verification_risk = run_external_verification(message)
        
        # If we need to update risk_level based on verification_risk, we could do it here
        # The prompt says "+20 risk", "+15 risk" etc. Let's add it to the final risk score.
        if verification_risk > 0:
            risk_result["risk_score_final"] = min(100, risk_result.get("risk_score_final", 0) + verification_risk)
            # update danger level if it wasn't already critical
            if risk_result["risk_score_final"] >= 85:
                risk_result["risk_level"] = "Critical"
            elif risk_result["risk_score_final"] >= 60:
                risk_result["risk_level"] = "High"
            action_result = senior_communication_action_agent.execute(risk_result["risk_level"])
    else:
        print("Skipping External Verification Layer (conditions not met).")
    
    # Combine outputs into final JSON
    final_output = {
        "input_processing": input_result,
        "scam_detection": detect_output,
        "pattern_analysis": pattern_result,
        "memory_context": memory_result,
        "risk_assessment": risk_result,
        "communication_action": action_result
    }
    
    if external_verification_result is not None:
        final_output["external_verification"] = external_verification_result
        
    return final_output

if __name__ == "__main__":
    input_data = input("Enter message or path to audio file to analyze: ")
    output = run_scam_analysis(input_data)
    print("\n===============================")
    print("FINAL PIPELINE OUTPUT")
    print("===============================\n")
    print(json.dumps(output, indent=2))