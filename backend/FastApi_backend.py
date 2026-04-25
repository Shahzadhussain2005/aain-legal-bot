from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn

from RAG_pipeline import ask_question

app = FastAPI(
    title="AAIN — Pakistan Legal AI",
    description="AI powered legal assistant for Pakistani laws",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuestionRequest(BaseModel):
    question: str
    mode: Optional[str] = "simple"
    doc_type: Optional[str] = None
    year: Optional[int] = None
    session_id: Optional[str] = "default"

class QuestionResponse(BaseModel):
    question: str
    answer: str
    sources: list
    citations: list
    mode: str
    chunks_used: int
    session_id: str

@app.get("/health")
def health_check():
    return {
        "status": "online",
        "app": "AAIN Legal AI",
        "version": "1.0.0"
    }

@app.post("/ask", response_model=QuestionResponse)
def ask(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    if request.mode not in ["simple", "lawyer"]:
        raise HTTPException(status_code=400, detail="Mode must be either 'simple' or 'lawyer'")

    result = ask_question(
        question=request.question,
        mode=request.mode,
        doc_type=request.doc_type,
        year=request.year,
        session_id=request.session_id
    )

    return result

@app.get("/sources")
def get_sources():
    return {
        "sources": [
            {"name": "Constitution of Pakistan 1973", "type": "constitution", "year": 1973},
            {"name": "Constitution of Pakistan 1962", "type": "constitution", "year": 1962},
            {"name": "Constitution of Pakistan 1956", "type": "constitution", "year": 1956},
            {"name": "Pakistan Penal Code 1860", "type": "criminal_law", "year": 1860},
            {"name": "Code of Criminal Procedure 1898", "type": "criminal_procedure", "year": 1898},
            {"name": "Motor Vehicles Ordinance 1965", "type": "traffic_law", "year": 1965},
            {"name": "Motor Vehicles Rules 1969", "type": "traffic_law", "year": 1969},
            {"name": "National Highway Safety Ordinance 2000", "type": "traffic_law", "year": 2000},
            {"name": "Revised Traffic Fines 2019", "type": "traffic_fines", "year": 2019},
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "FastApi_backend:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )