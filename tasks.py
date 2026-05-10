from crewai import Task
from agents import scam_detection_agent
from models import ScamDetectionOutput

def create_pipeline_tasks(message: str) -> list[Task]:
    # Only ScamDetectionAgent uses CrewAI Tasks in this refactored architecture
    task_detect = Task(
        description=f"Analyze the following raw message targeting a senior citizen:\n\n'{message}'\n\n"
                    "Extract the `scam_type` (MUST be exactly one of: 'Phishing', 'UPI Fraud', 'Emergency Scam', 'Impersonation Scam', 'Prize Scam', 'OTP Scam', 'Wrong Transfer Scam'), "
                    "describe the `manipulation_type`, provide an initial `risk_score_initial` (0-100), "
                    "and provide your detection `confidence` (0-100).\n\n"
                    "YOU MUST STRICTLY OUTPUT EXACTLY AND ONLY VALID JSON.\n"
                    "NO MARKDOWN. NO CODE BLOCKS. NO EXPLANATIONS.",
        expected_output='{"scam_type": "...", "manipulation_type": "...", "risk_score_initial": 80, "confidence": 95}',
        agent=scam_detection_agent
    )

    return [task_detect]