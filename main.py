from fastapi import FastAPI
import nltk
nltk.download("stopwords")
nltk.download("wordnet")
nltk.download("omw-1.4")
from nltk.corpus import stopwords
from pydantic import BaseModel
from typing import List
from fastapi.middleware.cors import CORSMiddleware
from app.url_extractor import extract_text_from_url
from app.predictor import predict_job
from fastapi import UploadFile, File
import tempfile
import os
from app.pdf_extractor import extract_text_from_pdf
from app.history import create_table, save_prediction, get_history

create_table()
app = FastAPI(
    title="Fake Job Scam Detector API",
    version="1.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],     
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class JobRequest(BaseModel):
    text: str

class URLRequest(BaseModel):
    url: str


class RulesTriggered(BaseModel):
    salary: List[str]
    payment: List[str]
    contact: List[str]
    scam_phrases: List[str]


class PredictionResponse(BaseModel):
    prediction: int

    fraud_probability: float

    confidence: str

    confidence_score: int

    company_name: str

    company_verified: bool

    company_score: int

    overall_score: int

    risk_level: str

    recommendation: str

    summary: str

    rules_triggered: RulesTriggered

    reasons: List[str]


@app.get("/")
def home():
    return {
        "message": "Fake Job Scam Detector API is running."
    }


@app.post("/predict", response_model=PredictionResponse)
def predict(request: JobRequest):

    result = predict_job(request.text)

    save_prediction(result)

    return result

@app.post("/predict-url", response_model=PredictionResponse)
def predict_url(request: URLRequest):

    text = extract_text_from_url(request.url)

    result = predict_job(text)

    save_prediction(result)

    return result

@app.post("/predict-pdf", response_model=PredictionResponse)
async def predict_pdf(file: UploadFile = File(...)):

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(await file.read())
        temp_path = temp_file.name

    try:
        text = extract_text_from_pdf(temp_path)

        result = predict_job(text)

        save_prediction(result)

    finally:
        os.remove(temp_path)

    return result

@app.get("/history")
def history():

    return get_history()