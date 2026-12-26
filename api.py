from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from rag_engine import chat_with_ai, analyze_code
from finance_engine import analyze_stock

app = FastAPI(title="DocuMind API")

class AskRequest(BaseModel):
    question: str
    model: str = "llama3.1:8b"

class AskResponse(BaseModel):
    answer: str
    citations: List[str]

class TickerRequest(BaseModel):
    ticker: str
    period: str = "6mo"

class TickerResponse(BaseModel):
    metrics: Dict[str, float]
    chart_json: Dict[str, Any]

class CodeRequest(BaseModel):
    code: str
    model: str = "qwen2.5-coder:7b"

@app.post("/ask-docs", response_model=AskResponse)
def ask_docs_endpoint(req: AskRequest):
    try:
        answer, citations = chat_with_ai(req.question, [], model_name=req.model)
        return AskResponse(answer=answer, citations=citations)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-ticker", response_model=TickerResponse)
def analyze_ticker_endpoint(req: TickerRequest):
    try:
        result = analyze_stock(req.ticker, req.period)
        return TickerResponse(metrics=result["metrics"], chart_json=result["chart_json"])
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/review-code")
def review_code_endpoint(req: CodeRequest):
    try:
        return {"review": analyze_code(req.code, model_name=req.model)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
