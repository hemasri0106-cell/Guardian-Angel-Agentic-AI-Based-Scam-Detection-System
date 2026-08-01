import sys
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.append(str(PROJECT_ROOT))

from evaluation.evaluate import process_single_message

msg = "Dear Customer, your NetBanking access is disabled. Update PAN card urgently at http://bit.ly/hdfcbank_verify to restore services."
row = {"id": 1, "message": msg, "is_scam": 1, "scam_type": "Phishing"}

print("Running pipeline for single message...")
idx, pred_record, agent_lat = process_single_message((0, row))
print("Done.")
