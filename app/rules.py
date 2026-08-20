import re

# -----------------------------
# Regex Patterns
# -----------------------------

salary_pattern = r"(\$|₹|£|€)\s?\d[\d,]*(?:\s?-\s?(?:\$|₹|£|€)?\d[\d,]*)?"

contact_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'


# -----------------------------
# Keyword Lists
# -----------------------------

payment_keywords = [
    "registration fee",
    "security deposit",
    "training fee",
    "processing fee",
    "pay first",
    "payment required"
]

scam_phrases = [
    "work from home",
    "earn money fast",
    "earn $",
    "apply now",
    "limited seats",
    "no experience required",
    "weekly income",
    "daily income",
    "urgent hiring",
    "whatsapp"
]


# -----------------------------
# Detection Functions
# -----------------------------

def detect_salary(text):
    matches = re.finditer(salary_pattern, text, re.IGNORECASE)
    return [match.group() for match in matches]


def detect_payment(text):
    text = text.lower()
    return [word for word in payment_keywords if word in text]


def detect_contact(text):
    return re.findall(contact_pattern, text, re.IGNORECASE)


def detect_scam_phrases(text):
    text = text.lower()
    return [phrase for phrase in scam_phrases if phrase in text]