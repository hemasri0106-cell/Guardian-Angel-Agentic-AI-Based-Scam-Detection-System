from crewai import Task
from agents import scam_detection_agent
from models import ScamDetectionOutput

def create_pipeline_tasks(message: str) -> list[Task]:
    # Only ScamDetectionAgent uses CrewAI Tasks in this refactored architecture
    task_detect = Task(
        description=f"Analyze the following raw message targeting a senior citizen:\n\n'{message}'\n\n"
                    "Evaluate with a production-grade cybersecurity classifier approach to minimize false positives.\n"
                    "First determine if the input is a scam (`is_scam`: boolean). Never assume every input is malicious.\n"
                    "Extract `scam_type` (MUST be 'None' if is_scam is false, or strictly one of: 'Phishing', 'UPI Fraud', 'Emergency Scam', 'Impersonation Scam', 'Prize Scam', 'OTP Scam', 'Wrong Transfer Scam').\n"
                    "Provide `manipulation_type` ('None' if legitimate), `risk_score_initial` (0-20 Normal, 21-40 Minor, 41-60 Suspicious, 61-80 Likely Scam, 81-100 Confident Scam), "
                    "`confidence` (0-100), array of `reason` explanations, `evidence_flags`, and `extracted_entities`.\n\n"
                    "YOU MUST STRICTLY OUTPUT EXACTLY AND ONLY VALID JSON.\n"
                    "NO MARKDOWN. NO CODE BLOCKS. NO EXPLANATIONS.",
        expected_output='{"is_scam": false, "scam_type": "None", "manipulation_type": "None", "risk_score_initial": 10, "confidence": 95, "reason": ["Normal conversation", "No scam indicators detected"]}',
        agent=scam_detection_agent
    )

    return [task_detect]