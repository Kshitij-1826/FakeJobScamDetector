import joblib

from app.preprocessing import clean_text
from app.rules import (
    detect_salary,
    detect_payment,
    detect_contact,
    detect_scam_phrases
)
from app.company_checker import check_company

model = joblib.load("models/logistic_model.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")


def risk_level(probability):
    if probability >= 0.80:
        return "HIGH"
    elif probability >= 0.40:
        return "MEDIUM"
    else:
        return "LOW"

def recommendation(level):

    if level == "HIGH":
        return "❌ Avoid Applying"

    elif level == "MEDIUM":
        return "⚠ Verify Company Before Applying"

    else:
        return "✅ Appears Genuine"

def calculate_company_score(salary, payment, contact, scam):

    score = 100

    if payment:
        score -= 30

    if contact:
        score -= 15

    if salary:
        score -= 10

    if scam:
        score -= 10

    return max(score, 0)

def predict_job(post_text):

    cleaned = clean_text(post_text)

    vector = vectorizer.transform([cleaned])

    probability = float(model.predict_proba(vector)[0][1])
    confidence_score = round(probability * 100)

    prediction = int(model.predict(vector)[0])

    salary = detect_salary(post_text)
    payment = detect_payment(post_text)
    contact = detect_contact(post_text)
    scam = detect_scam_phrases(post_text)
    company = check_company(post_text)
    overall_score = int(
        (company["score"] * 0.4) +
        ((100 - confidence_score) * 0.6)
    )

    company_score = calculate_company_score(
    salary,
    payment,
    contact,
    scam
)

    reasons = []

    for s in salary:
        reasons.append(f"Salary detected: {s}")

    for p in payment:
        reasons.append(f"Payment request: {p}")

    for c in contact:
        reasons.append(f"Contact information found: {c}")

    for phrase in scam:
        reasons.append(f"Scam phrase detected: {phrase}")

    if probability >= 0.80:
        risk = "High"

    elif probability >= 0.50:
        risk = "Medium"

    else:
        risk = "Low"

    level = risk_level(probability)

    return {
        "prediction": int(prediction),

        "fraud_probability": round(float(probability), 4),

        "confidence": f"{probability*100:.2f}%",

        "confidence_score": confidence_score,

        "overall_score": overall_score,

        "company_name": company["company_name"],

        "company_verified": company["verified"],

        "company_score": company["score"],

        "risk_level": level,

        "recommendation": recommendation(level),

        "summary": (
            "This job posting is highly likely to be fraudulent."
            if level == "HIGH"
            else
            "This job posting contains some suspicious indicators."
            if level == "MEDIUM"
            else
            "This job posting appears to be genuine."
        ),

        "rules_triggered": {
        "salary": salary,
        "payment": payment,
        "contact": contact,
        "scam_phrases": scam
        },

    "reasons": reasons
}