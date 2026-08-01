from pydantic import BaseModel, Field
from typing import List, Optional

class EvidenceFlags(BaseModel):
    contains_otp_request: bool = Field(default=False, description="True if input asks for OTP or verification code.")
    contains_payment_request: bool = Field(default=False, description="True if input requests money or payment.")
    contains_urgency: bool = Field(default=False, description="True if input creates artificial time pressure or threat.")
    contains_fear: bool = Field(default=False, description="True if input threatens legal action, arrest, or loss.")
    contains_suspicious_url: bool = Field(default=False, description="True if input contains untrusted or suspicious links.")
    contains_impersonation: bool = Field(default=False, description="True if input pretends to be authority, bank, or family member.")

class ScamDetectionOutput(BaseModel):
    is_scam: bool = Field(description="True if the message is determined to be a scam, False otherwise.")
    is_potential_scam: bool = Field(default=False, description="Backward compatible flag matching is_scam.")
    scam_type: str = Field(description="MUST be 'None' if is_scam is False, or strictly one of: 'Phishing', 'UPI Fraud', 'Emergency Scam', 'Impersonation Scam', 'Prize Scam', 'OTP Scam', 'Wrong Transfer Scam'.")
    manipulation_type: str = Field(description="The psychological manipulation tactic used, e.g., 'Urgency', 'Fear', 'Greed', or 'None'.")
    risk_score_initial: int = Field(description="Initial risk score (0-100) using 5 tiers: 0-20 (Normal), 21-40 (Minor), 41-60 (Suspicious), 61-80 (Likely Scam), 81-100 (Highly Confident Scam).")
    confidence: int = Field(description="Confidence in assessment (0-100).")
    reason: List[str] = Field(description="Array of evidence-based reasons explaining the classification.")
    evidence_flags: Optional[EvidenceFlags] = Field(default=None, description="Structured evidence flags extracted from the message.")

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

