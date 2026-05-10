from pydantic import BaseModel, Field

class ScamDetectionOutput(BaseModel):
    scam_type: str = Field(description="The type of scam detected. MUST be exactly one of: 'Phishing', 'UPI Fraud', 'Emergency Scam', 'Impersonation Scam', 'Prize Scam', 'OTP Scam', 'Wrong Transfer Scam'.")
    manipulation_type: str = Field(description="The psychological manipulation tactic used, e.g., 'Urgency', 'Fear', 'Greed'.")
    risk_score_initial: int = Field(description="Initial risk score from 0 to 100.")
    confidence: int = Field(description="Confidence in the scam assessment (0-100).")

class PatternFlags(BaseModel):
    otp_detected: bool = Field(description="True if OTP, one time password, or verification code keywords are found.")
    urgency_detected: bool = Field(description="True if urgent, immediately, right now, blocked, suspend, legal action, or final warning are found.")
    link_detected: bool = Field(description="True if http, https, .xyz, bit.ly, or .ru are found.")
    numeric_pattern_detected: bool = Field(description="True if any number with 5 or more digits is found.")

class PatternAnalysisOutput(BaseModel):
    pattern_score: int = Field(description="The calculated pattern score (0-100).")
    pattern_flags: PatternFlags = Field(description="Flags indicating which patterns were detected.")

class RiskOutput(BaseModel):
    risk_score_final: int = Field(description="The final calculated risk score (0-100).")
    risk_level: str = Field(description="Risk categorization: 'Low', 'Medium', 'High', or 'Critical'.")

class ExplanationActionOutput(BaseModel):
    warning_message: str = Field(description="Simple safety warning explanation for a senior citizen.")
    recommended_action: str = Field(description="Recommended immediate protective action.")
    alert_family: bool = Field(description="Boolean flag whether to escalate and alert family members.")
