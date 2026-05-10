import os
from dotenv import load_dotenv
from crewai import Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import analyze_patterns, calculate_risk_score, generate_communication

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    verbose=True,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# CrewAI ScamDetectionAgent removed - logic moved to default Gemini natively in input_tools

from memory import process_memory
from input_tools import process_input

# 1.5 InputAgent (Pure Python rule-based preprocessor)
class InputAgent:
    def execute(self, input_data: str) -> dict:
        print("Executing InputAgent (Deterministic STT Preprocessor)...")
        return process_input(input_data)

# 2. PatternAnalysisAgent (Pure Python rule-based)
class PatternAnalysisAgent:
    def execute(self, message: str) -> dict:
        print("Executing PatternAnalysisAgent (Deterministic)...")
        return analyze_patterns(message)

# 3. MemoryAgent (Pure Python rule-based)
class MemoryAgent:
    def execute(self, message: str, scam_type: str, current_risk_score: int) -> dict:
        print("Executing MemoryAgent (Deterministic)...")
        return process_memory(message, scam_type, current_risk_score)

# 4. RiskAssessorAgent (Deterministic Python)
class RiskAssessorAgent:
    def execute(self, risk_score_initial: int, pattern_score: int, memory_score: int) -> dict:
        print("Executing RiskAssessorAgent (Deterministic)...")
        return calculate_risk_score(risk_score_initial, pattern_score, memory_score)

# 5. SeniorCommunicationActionAgent (No LLM)
class SeniorCommunicationActionAgent:
    def execute(self, risk_level: str) -> dict:
        print("Executing SeniorCommunicationActionAgent (Deterministic)...")
        return generate_communication(risk_level)

pattern_analysis_agent = PatternAnalysisAgent()
memory_agent = MemoryAgent()
risk_assessor_agent = RiskAssessorAgent()
senior_communication_action_agent = SeniorCommunicationActionAgent()
input_agent = InputAgent()