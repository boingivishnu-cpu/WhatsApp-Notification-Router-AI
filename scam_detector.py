"""
=============================================
Scam Detection Engine
=============================================
"""

import re
import torch

try:
    from transformers import pipeline
except ImportError:
    pipeline = None

try:
    from .config import SCAM_MODEL
except ImportError:  # pragma: no cover - fallback for direct script execution
    try:
        from config import SCAM_MODEL
    except ImportError:
        SCAM_MODEL = "mrm8488/bert-tiny-finetuned-sms-spam-detection"

# ------------------------------------------
# Singleton
# ------------------------------------------
_classifier = None
_model_failed = False


def load_scam_model():
    global _classifier, _model_failed

    if _classifier is not None or _model_failed or pipeline is None:
        return _classifier

    try:
        print("Loading Scam Detection Model:", SCAM_MODEL)
        device = 0 if torch.cuda.is_available() else -1
        _classifier = pipeline(
            "zero-shot-classification",
            model=SCAM_MODEL,
            device=device,
        )
        print("Scam Model Loaded Successfully.")
    except Exception as e:
        print(f"Scam model could not be loaded ({e}). Falling back to heuristic scam engine.")
        _model_failed = True
        _classifier = None

    return _classifier


SCAM_LABELS = [
    "scam",
    "phishing",
    "fraud",
    "legitimate",
    "important",
    "advertisement",
]


def heuristic_scam_score(message: str) -> float:
    text = (message or "").lower()
    risk = 0.0

    # Suspicious link patterns & TLDs
    if re.search(r"https?://[^\s]+", text):
        risk += 0.25
        if re.search(r"\.(xyz|cz|tk|top|work|gq|ml|ru|link|click|site|cf)/", text) or re.search(r"-\w+\.xyz", text):
            risk += 0.50

    # Phishing / Scam Keywords
    phishing_keywords = [
        "kyc", "verify", "suspended", "account locked", "yono", "bank alert",
        "update immediately", "claim prize", "lottery", "win 1000", "otp", "pin",
        "password", "urgent action required", "click link", "unusual login"
    ]
    
    matches = sum(1 for kw in phishing_keywords if kw in text)
    if matches > 0:
        risk += min(0.60, matches * 0.25)

    # Legitimate signals
    if re.search(r"exam|university|college|doctor|clinic|lab|homework|syllabus|hospital", text):
        risk = max(0.0, risk - 0.30)

    return round(min(1.0, max(0.0, risk)), 2)


def detect_scam(message: str):
    classifier = load_scam_model()
    if classifier is None:
        risk = heuristic_scam_score(message)
        return {
            "scam": risk,
            "phishing": risk,
            "fraud": risk,
            "advertisement": 0.10 if "offer" in message.lower() else 0.0,
            "legitimate": 1.0 - risk
        }

    try:
        result = classifier(
            message,
            candidate_labels=SCAM_LABELS,
            multi_label=True,
        )
        return dict(zip(result["labels"], result["scores"]))
    except Exception:
        risk = heuristic_scam_score(message)
        return {
            "scam": risk,
            "phishing": risk,
            "fraud": risk,
            "advertisement": 0.10,
            "legitimate": 1.0 - risk
        }


def calculate_risk(scores):
    scam = scores.get("scam", 0)
    phishing = scores.get("phishing", 0)
    fraud = scores.get("fraud", 0)
    advertisement = scores.get("advertisement", 0)
    legitimate = scores.get("legitimate", 0)

    risk = (
        scam * 0.40 +
        phishing * 0.30 +
        fraud * 0.20 +
        advertisement * 0.10
    )
    risk -= legitimate * 0.20
    return round(min(1.0, max(0.0, risk)), 2)


def scam_analysis(message: str):
    scores = detect_scam(message)
    risk = calculate_risk(scores)

    if risk > 0.65:
        return {
            "is_scam": True,
            "risk": risk,
            "label": "mute",
            "reason": f"High scam probability ({int(risk*100)}%) detected"
        }

    if risk > 0.45:
        return {
            "is_scam": True,
            "risk": risk,
            "label": "digest",
            "reason": "Possible scam or unverified promotional link"
        }

    return {
        "is_scam": False,
        "risk": risk,
        "label": "safe",
        "reason": "Appears legitimate"
    }