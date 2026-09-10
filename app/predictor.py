import joblib

from app.preprocessing import clean_text
from app.rules import (
    detect_salary,
    detect_payment,
    detect_contact,
    detect_scam_phrases
)
from app.company_checker import check_company


# Load trained ML model and vectorizer
model = joblib.load("models/logistic_model.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")


# -------------------------------------------------
# RISK LEVEL
# Based ONLY on overall risk score
# -------------------------------------------------

def risk_level(score):

    if score <= 30:
        return "LOW"

    elif score <= 70:
        return "MEDIUM"

    else:
        return "HIGH"


# -------------------------------------------------
# RECOMMENDATION
# -------------------------------------------------

def recommendation(level):

    if level == "HIGH":
        return "❌ Avoid Applying"

    elif level == "MEDIUM":
        return "⚠ Verify Company Before Applying"

    else:
        return "✅ Appears Genuine"


# -------------------------------------------------
# SUMMARY
# -------------------------------------------------

def summary(level):

    if level == "HIGH":
        return "This job posting is highly likely to be fraudulent."

    elif level == "MEDIUM":
        return "This job posting contains some suspicious indicators."

    else:
        return "This job posting appears to be genuine."


# -------------------------------------------------
# RULE RISK SCORE
# -------------------------------------------------

def calculate_rule_risk(salary, payment, contact, scam):

    score = 0

    # Salary alone is only a small warning
    if salary:
        score += 10

    # Payment request is a strong warning
    if payment:
        score += 40

    # Personal contact information
    if contact:
        score += 15

    # Scam phrases
    if scam:
        score += min(len(scam) * 10, 30)

    return min(score, 100)


# -------------------------------------------------
# FINAL PREDICTION
# -------------------------------------------------

def predict_job(post_text):

    # -----------------------------
    # ML MODEL
    # -----------------------------

    cleaned = clean_text(post_text)

    vector = vectorizer.transform([cleaned])

    probability = float(
        model.predict_proba(vector)[0][1]
    )

    prediction = int(
        model.predict(vector)[0]
    )

    # ML fraud risk: 0-100
    ml_risk = probability * 100

    # -----------------------------
    # RULE DETECTION
    # -----------------------------

    salary = detect_salary(post_text)
    payment = detect_payment(post_text)
    contact = detect_contact(post_text)
    scam = detect_scam_phrases(post_text)

    # -----------------------------
    # COMPANY VERIFICATION
    # -----------------------------

    company = check_company(post_text)

    company_score = int(company["score"])

    # Convert company trust into risk
    # High company score = low risk
    company_risk = 100 - company_score

    # -----------------------------
    # RULE RISK
    # -----------------------------

    rule_risk = calculate_rule_risk(
        salary,
        payment,
        contact,
        scam
    )

    # -----------------------------
    # FINAL OVERALL RISK SCORE
    # -----------------------------

    overall_score = int(round(
        (ml_risk * 0.60) +
        (company_risk * 0.20) +
        (rule_risk * 0.20)
    ))

    # Always keep score between 0 and 100
    overall_score = max(0, min(overall_score, 100))

    # -----------------------------
    # RISK LEVEL
    # IMPORTANT:
    # Risk is now based on
    # overall_score
    # -----------------------------

    level = risk_level(overall_score)

    # -----------------------------
    # REASONS
    # -----------------------------

    reasons = []

    for s in salary:
        reasons.append(f"Salary detected: {s}")

    for p in payment:
        reasons.append(f"Payment request: {p}")

    for c in contact:
        reasons.append(
            f"Contact information found: {c}"
        )

    for phrase in scam:
        reasons.append(
            f"Scam phrase detected: {phrase}"
        )

    # -----------------------------
    # FINAL RESPONSE
    # -----------------------------

    return {

        "prediction": prediction,

        "fraud_probability": round(
            probability,
            4
        ),

        "confidence": f"{(1 - probability) * 100:.2f}%",

        "confidence_score": round(
            (1 - probability) * 100
        ),

        "company_name": company["company_name"],

        "company_verified": company["verified"],

        "company_score": company_score,

        "overall_score": overall_score,

        "risk_level": level,

        "recommendation": recommendation(level),

        "summary": summary(level),

        "rules_triggered": {

            "salary": salary,

            "payment": payment,

            "contact": contact,

            "scam_phrases": scam
        },

        "reasons": reasons
    }