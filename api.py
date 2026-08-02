from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
import uuid
import json

from main import run_scam_analysis

app = FastAPI(title="Guardian Angel API", description="Backend for Scam Detection System")

# Allow CORS for React frontend (Vite defaults to 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    message: str

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "Guardian Angel API"}

@app.post("/analyze")
def analyze_text(request: AnalyzeRequest):
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        results = run_scam_analysis(request.message)
        
        if "error" in results:
            raise HTTPException(status_code=500, detail=results["error"])
            
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-audio")
async def analyze_audio(file: UploadFile = File(...)):
    try:
        if not file.filename.endswith(('.mp3', '.wav')):
            raise HTTPException(status_code=400, detail="Only .mp3 and .wav files are supported")
            
        # Create temp directory if it doesn't exist
        os.makedirs("temp_audio", exist_ok=True)
        
        # Save file with unique name to prevent collisions
        temp_filename = f"temp_audio/{uuid.uuid4()}_{file.filename}"
        with open(temp_filename, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Run analysis
        results = run_scam_analysis(temp_filename)
        
        # Cleanup
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
            
        if "error" in results:
            raise HTTPException(status_code=500, detail=results["error"])
            
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

import pandas as pd

@app.get("/metrics")
def get_metrics():
    try:
        # Load summary metrics
        with open("evaluation/metrics.json", "r") as f:
            summary = json.load(f)
            
        # Load agent latency for executionTimeData
        latency_df = pd.read_csv("evaluation/agent_latency.csv")
        executionTimeData = []
        for _, row in latency_df.iterrows():
            executionTimeData.append({
                "name": row["agent"],
                "ms": float(row["avg_latency_ms"])
            })
            
        # Load predictions for risk and scam type distribution
        preds_df = pd.read_csv("evaluation/predictions.csv")
        
        # Risk Distribution
        risk_counts = preds_df["risk_level"].value_counts().to_dict()
        riskDistData = [{"name": str(k), "value": v} for k, v in risk_counts.items() if str(k) != 'nan']
        
        # Scam Type Distribution
        scam_counts = preds_df[preds_df["predicted_scam_type"] != "None"]["predicted_scam_type"].value_counts().to_dict()
        scamTypeData = [{"name": str(k), "value": v} for k, v in scam_counts.items() if str(k) != 'nan']
        
        # Memory Agent Hits (memory_score > 0)
        memory_hits = len(preds_df[preds_df["memory_score"] > 0])
        
        return {
            "summary": summary,
            "executionTimeData": executionTimeData,
            "riskDistData": riskDistData,
            "scamTypeData": scamTypeData,
            "memory_hits": memory_hits
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
