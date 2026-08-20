import re

trusted_companies = [
    "google",
    "microsoft",
    "amazon",
    "apple",
    "meta",
    "netflix",
    "oracle",
    "intel",
    "ibm",
    "accenture",
    "infosys",
    "tcs",
    "wipro",
    "capgemini",
    "cognizant",
    "deloitte",
    "ey",
    "kpmg",
    "pwc",
    "zoho",
    "hcl",
    "tech mahindra",
    "flipkart",
    "adobe"
]


def check_company(text):

    text = text.lower()

    for company in trusted_companies:

        if company in text:
            return {
                "company_name": company.title(),
                "verified": True,
                "score": 90
            }

    return {
        "company_name": "Unknown",
        "verified": False,
        "score": 35
    }