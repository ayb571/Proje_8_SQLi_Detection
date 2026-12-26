from pathlib import Path
import re

import joblib
import pandas as pd


from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator

from database import (
    init_db,
    add_analysis,
    get_history,
    clear_history
)


# --------------------------------------------------
# 1. PROJE YOLLARI VE MODELİN YÜKLENMESİ
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "04_Web_Arayuz"
MODEL_DIR = (
    BASE_DIR
    / "02_Model_Gelistirme"
    / "kaydedilen_modeller"
)

MODEL_PATH = MODEL_DIR / "logistic_regression_model.pkl"
VECTORIZER_PATH = MODEL_DIR / "tfidf_vectorizer.pkl"

model = joblib.load(MODEL_PATH)
tfidf = joblib.load(VECTORIZER_PATH)


# --------------------------------------------------
# 2. FASTAPI UYGULAMASI
# --------------------------------------------------

app = FastAPI(
    title="SQL Injection Detection API",
    description="Makine öğrenmesi tabanlı SQL Injection tespit sistemi.",
    version="1.0.0"
)


@app.on_event("startup")
def startup():
    init_db()


# --------------------------------------------------
# 3. İSTEK MODELİ
# --------------------------------------------------

class QueryRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Analiz edilecek SQL sorgusu"
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value):
        if not value.strip():
            raise ValueError(
                "SQL sorgusu boş veya yalnızca boşluklardan oluşamaz."
            )
        return value


# --------------------------------------------------
# 4. ŞÜPHELİ ÖĞELERİN BELİRLENMESİ
# --------------------------------------------------

def find_suspicious_elements(query):

    patterns = {
        "SQL yorum işaretleri": r"--|#|/\*|\*/",
        "OR/AND koşulları": r"\b(OR|AND)\b",
        "UNION kullanımı": r"\bUNION\b",
        "SELECT ifadesi": r"\bSELECT\b",
        "SQL zaman fonksiyonları": r"\b(SLEEP|BENCHMARK|WAITFOR)\b",
        "SQL sistem ifadeleri": r"\b(DROP|DELETE|INSERT|UPDATE|ALTER)\b",
        "Tırnak işaretleri": r"['\"]"
    }

    findings = []

    for description, pattern in patterns.items():
        if re.search(pattern, query, re.IGNORECASE):
            findings.append(description)

    return findings


# --------------------------------------------------
# 5. TEHLİKE SEVİYESİ
# --------------------------------------------------

def determine_severity(is_malicious, confidence):

    if not is_malicious:
        return "Düşük"

    if confidence >= 0.90:
        return "Yüksek"

    if confidence >= 0.70:
        return "Orta"

    return "Düşük"


# --------------------------------------------------
# 6. MODEL TAHMİNİ
# --------------------------------------------------

def analyze_query(query):

    transformed_query = tfidf.transform([query])

    prediction = model.predict(transformed_query)[0]

    probabilities = model.predict_proba(transformed_query)[0]

    classes = list(model.classes_)

    malicious_index = classes.index("Malicious")

    confidence = float(probabilities[malicious_index])

    is_malicious = prediction == "Malicious"

    suspicious_elements = find_suspicious_elements(query)

    severity = determine_severity(
        is_malicious,
        confidence
    )

    return {
        "query": query,
        "prediction": str(prediction),
        "is_malicious": bool(is_malicious),
        "confidence": round(confidence * 100, 2),
        "severity": severity,
        "suspicious_elements": suspicious_elements
    }


# --------------------------------------------------
# 7. ANA SAYFA
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "SQL Injection Detection API çalışıyor.",
        "documentation": "/docs"
    }

# --------------------------------------------------
# 7.1 WEB ARAYÜZÜ
# --------------------------------------------------

@app.get("/app", include_in_schema=False)
def web_app():

    return FileResponse(
        WEB_DIR / "index.html",
        media_type="text/html"
    )
# --------------------------------------------------
# 8. HIZLI ANALİZ
# --------------------------------------------------

@app.post("/api/analyze/quick")
def quick_analysis(request: QueryRequest):

    try:
        result = analyze_query(request.query)

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Analiz hatası: {str(error)}"
        )


# --------------------------------------------------
# 9. TAM ANALİZ VE GEÇMİŞE KAYIT
# --------------------------------------------------

@app.post("/api/analyze")
def full_analysis(request: QueryRequest):

    try:
        result = analyze_query(request.query)

        add_analysis(
            query=result["query"],
            is_malicious=result["is_malicious"],
            confidence=result["confidence"],
            severity=result["severity"],
            suspicious_elements=result["suspicious_elements"]
        )

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Analiz hatası: {str(error)}"
        )


# --------------------------------------------------
# 10. ANALİZ GEÇMİŞİ
# --------------------------------------------------

@app.get("/api/history")
def analysis_history(
    search: str = Query(default=""),
    severity: str = Query(default="")
):

    history = get_history()

    if search:
        history = [
            item for item in history
            if search.lower() in item["query"].lower()
        ]

    if severity:
        history = [
            item for item in history
            if item["severity"].lower() == severity.lower()
        ]

    return {
        "total": len(history),
        "history": history
    }


# --------------------------------------------------
# 11. GEÇMİŞİ TEMİZLE
# --------------------------------------------------

@app.delete("/api/history")
def delete_history():

    clear_history()

    return {
        "message": "Analiz geçmişi temizlendi."
    }


# --------------------------------------------------
# 12. MODEL PERFORMANSI
# --------------------------------------------------

@app.get("/api/models/performance")
def model_performance():

    results_path = (
        BASE_DIR
        / "02_Model_Gelistirme"
        / "model_performans_sonuclari.csv"
    )

    if not results_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Model performans dosyası bulunamadı."
        )

    results = pd.read_csv(results_path)

    return {
        "models": results.to_dict(orient="records"),
        "best_model": "Logistic Regression",
        "reason": (
            "Karşılaştırılan modeller arasında "
            "en dengeli Accuracy, Precision, Recall "
            "ve F1-Score değerlerine sahiptir."
        )
    }
