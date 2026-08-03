# Guardian Angel: Agentic AI Scam Detection System

Guardian Angel is an AI-powered scam detection system designed to protect senior citizens from digital fraud. It analyzes both text messages and audio recordings using a hybrid multi-agent architecture that combines Large Language Models with deterministic security rules to identify phishing, UPI fraud, impersonation scams, OTP scams, and other social engineering attacks.

## Live Demo

**Frontend:** https://guardian-angel-agentic-ai-based-scam-detection-syste-c6m3ke8qa.vercel.app

**Backend API:** https://guardian-angel-agentic-ai-based-scam.onrender.com/docs

---

## Features

- Agentic AI-powered scam detection using a hybrid multi-agent architecture
- Detects phishing, UPI fraud, OTP scams, impersonation, emergency scams, and more
- Supports both text messages and audio recordings
- Uses Google Gemini for intelligent scam analysis
- Interactive dashboard with evaluation metrics
- External verification for suspicious URLs, emails, and phone numbers
- Fully deployed using React, FastAPI, Vercel, and Render

---
# 📸 Application Preview

<details>
<summary><strong>🏠 Home Page</strong></summary>

<br>

> Landing page introducing Guardian Angel and its key capabilities.

![Home Page](assets/home)

</details>

---

<details>
<summary><strong>🚨 Scam Detection</strong></summary>

<br>

> Analyze text messages or audio recordings and receive real-time scam classification, risk level, and personalized safety recommendations.

![Scam Detection](assets/detection)

</details>

---

<details>
<summary><strong>📊 Dashboard</strong></summary>

<br>

> Interactive dashboard displaying scam statistics, execution latency, evaluation metrics, and overall system performance.

![Dashboard](assets/dashboard)

</details>

---

<details>
<summary><strong>📈 Evaluation Results</strong></summary>

<br>

> Performance evaluation including Accuracy, Precision, Recall, F1-Score, Confusion Matrix, and Agent Execution Latency.

![Evaluation](assets/evaluation)

</details>

---

## System Architecture

```
React Frontend
       │
       ▼
FastAPI Backend
       │
       ▼
Input Agent (Gemini)
       │
       ▼
Pattern Analysis Agent
       │
       ▼
Memory Agent
       │
       ▼
Risk Assessment Agent
       │
       ▼
Communication Agent
       │
       ▼
External Verification
```

---

## Tech Stack

### Frontend
- React (Vite)
- TypeScript
- Tailwind CSS

### Backend
- FastAPI
- Python
- Uvicorn

### AI & ML
- Google Gemini API
- Agentic AI Architecture
- Rule-Based Pattern Analysis
- Scikit-learn (Evaluation)

### Database
- SQLite

### APIs
- Google Gemini API
- NumLookup
- ZeroBounce

### Deployment
- Vercel (Frontend)
- Render (Backend)

---

## Evaluation

The project includes an evaluation framework for benchmarking scam detection performance using a labeled dataset.

Metrics include:
- Accuracy
- Precision
- Recall
- F1 Score
- Confusion Matrix
- Agent Execution Latency

---

## Project Structure

```
frontend/            # React application
evaluation/          # Benchmarking & metrics
api.py               # FastAPI server
main.py              # AI pipeline
agents.py            # Agent implementations
external_verification.py
models.py
```

---

## Running Locally

```bash
git clone <https://github.com/hemasri0106-cell/Guardian-Angel-Agentic-AI-Based-Scam-Detection-System>

cd Guardian-Angel

pip install -r requirements.txt

uvicorn api:app --reload
```

Frontend:

```bash
cd frontend

npm install

npm run dev
```

---

## Author

**Hemasri Challa**

B.E. Computer Science & Engineering (AI & ML)

CMR Institute of Technology
