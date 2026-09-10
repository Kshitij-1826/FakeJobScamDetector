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
    matches = re.finditer(
        salary_pattern,
        text,
        re.IGNORECASE
    )

    return [match.group() for match in matches]


def detect_payment(text):
    """
    Detects payment-related requests while ignoring
    explicitly negated statements such as:

    "No registration fee is required."
    "We do not charge a registration fee."
    "There is no payment required."
    """

    text = text.lower()

    detected = []

    for keyword in payment_keywords:

        # Find every occurrence of the payment keyword
        for match in re.finditer(
            re.escape(keyword),
            text,
            re.IGNORECASE
        ):

            start = match.start()

            # Look at the text immediately before the keyword.
            # This helps detect phrases such as:
            #
            # "no registration fee"
            # "not a registration fee"
            # "without registration fee"
            #
            preceding_text = text[max(0, start - 60):start]

            negation_patterns = [
                r"\bno\b",
                r"\bnot\b",
                r"\bwithout\b",
                r"\bnever\b",
                r"\bdoes not\b",
                r"\bdo not\b",
                r"\bdon't\b",
                r"\bdoesn't\b",
                r"\bfree of\b"
            ]

            is_negated = any(
                re.search(pattern, preceding_text)
                for pattern in negation_patterns
            )

            if not is_negated:
                detected.append(keyword)
                break

    return detected


def detect_contact(text):
    return re.findall(
        contact_pattern,
        text,
        re.IGNORECASE
    )


def detect_scam_phrases(text):
    text = text.lower()

    return [
        phrase
        for phrase in scam_phrases
        if phrase in text
    ]