# FinSight AI - Fraud and Risk Intelligence Platform

A senior-level Python and Generative AI portfolio project for real-time fraud
detection, transaction risk scoring, KYC risk review, and explainable analyst
support. The demo uses only synthetic financial records.

## Architecture

- FastAPI REST and Server-Sent Events API
- Scikit-learn supervised fraud model and Isolation Forest anomaly model
- Deterministic policy engine for hard risk rules
- Lightweight BM25 retrieval over an internal financial policy knowledge base
- OpenAI-compatible or Gemini-compatible GenAI explanation generation
- Provider-free fallback explanations for offline demos
- Interactive dashboard and synthetic live transaction feed

## Setup

```powershell
cd "C:\Users\mdsha\Desktop\Naresh_IT\AI Engineering\AI_LLM_PROJ\fintech-ai"
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set one provider before startup:

```powershell
$env:OPENAI_API_KEY="your-key"
$env:OPENAI_MODEL="gpt-4o-mini"
```

or:

```powershell
$env:GEMINI_API_KEY="your-key"
$env:GEMINI_MODEL="gemini-2.0-flash"
```

## Run

```powershell
uvicorn app:app --reload
```

Open http://127.0.0.1:8000. API docs are at http://127.0.0.1:8000/docs.

## Test

```powershell
pytest -q
```

## Key API

- `POST /api/analyze` - analyze one transaction and stream an explanation
- `GET /api/health` - service and model health
- `GET /api/transactions` - synthetic transaction feed
- `GET /api/cases` - risk-case queue

This system is a portfolio demonstration, not a production credit or fraud decision engine.
