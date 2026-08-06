"""
=========================================================
AI Text Processing Engine
WhatsApp Notification Router
=========================================================
"""

import json
import torch

try:
    from .scam_detector import scam_analysis
    from .config import TEXT_MODEL
except ImportError:  # pragma: no cover - fallback for direct script execution
    from scam_detector import scam_analysis
    try:
        from config import TEXT_MODEL
    except ImportError:
        TEXT_MODEL = "Qwen/Qwen2.5-Coder-1.5B-Instruct"

try:
    from transformers import (
        AutoTokenizer,
        AutoModelForCausalLM,
        pipeline,
    )
except ImportError:
    pipeline = None

# -------------------------------------------------------
# Singleton
# -------------------------------------------------------
_generator = None
_tokenizer = None
_model = None
_llm_failed = False


def load_model():
    """
    Loads Hugging Face LLM safely with fallback.
    """
    global _generator, _tokenizer, _model, _llm_failed

    if _generator is not None or _llm_failed or pipeline is None:
        return _generator

    try:
        print("Loading Language Model:", TEXT_MODEL)
        _tokenizer = AutoTokenizer.from_pretrained(
            TEXT_MODEL,
            trust_remote_code=True,
        )
        _model = AutoModelForCausalLM.from_pretrained(
            TEXT_MODEL,
            torch_dtype=torch.float16 if (torch is not None and torch.cuda.is_available()) else torch.float32,
            device_map="auto" if (torch is not None and torch.cuda.is_available()) else None,
            trust_remote_code=True,
        )
        _generator = pipeline(
            "text-generation",
            model=_model,
            tokenizer=_tokenizer,
        )
        print("Model Loaded Successfully.")
    except Exception as e:
        print(f"HuggingFace LLM loading deferred ({e}). Intelligent rule engine active.")
        _llm_failed = True
        _generator = None

    return _generator


def generate(prompt: str):
    generator = load_model()
    if generator is None:
        return None

    try:
        output = generator(
            prompt,
            max_new_tokens=250,
            do_sample=False,
            temperature=0.2,
            return_full_text=False,
        )
        return output[0]["generated_text"]
    except Exception:
        return None


def safe_json(text):
    if not text:
        return None
    try:
        return json.loads(text)
    except Exception:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            try:
                return json.loads(text[start:end + 1])
            except Exception:
                pass
    return None


SYSTEM_PROMPT = """
You are an AI Notification Router.
Classify WhatsApp messages into: notify, digest, mute.
Respond ONLY in JSON:
{ "label": "", "confidence": 0.0, "reason": "" }
"""

EMERGENCY_KEYWORDS = [
    "accident", "emergency", "hospital", "ambulance", "fire",
    "blood", "critical", "urgent", "help", "earthquake", "flood", "police"
]

PAYMENT_KEYWORDS = [
    "payment due", "invoice", "salary", "upi", "bank", "refund", "credited", "debited", "fee", "fees"
]

CALENDAR_KEYWORDS = [
    "meeting", "tomorrow", "today", "exam", "deadline", "interview", "event", "appointment", "schedule"
]

ADVERTISEMENT_KEYWORDS = [
    "sale", "offer", "discount", "buy now", "limited offer", "coupon", "cashback", "promo"
]


def contains_direct_mention(message, username):
    if not username:
        return False
    return f"@{username.lower()}" in message.lower()


def keyword_match(message, keywords):
    text = (message or "").lower()
    return any(word in text for word in keywords)


def apply_rules(message, user, sender):
    text = (message or "").lower()

    # Emergency
    if keyword_match(text, EMERGENCY_KEYWORDS):
        return {
            "label": "notify",
            "confidence": 0.99,
            "reason": "Emergency or urgent safety alert detected"
        }

    # Direct Mention
    if contains_direct_mention(text, user.get("name", "")):
        return {
            "label": "notify",
            "confidence": 0.96,
            "reason": "Direct user mention in message"
        }

    # Trusted sender + payment / deadline
    if sender.get("trusted") and keyword_match(text, PAYMENT_KEYWORDS):
        return {
            "label": "notify",
            "confidence": 0.95,
            "reason": "Payment deadline from trusted contact"
        }

    # Calendar & Exam
    if keyword_match(text, CALENDAR_KEYWORDS):
        return {
            "label": "notify" if ("urgent" in text or "exam" in text) else "digest",
            "confidence": 0.90,
            "reason": "Upcoming event or exam notification"
        }

    # Advertisement
    if keyword_match(text, ADVERTISEMENT_KEYWORDS):
        return {
            "label": "mute",
            "confidence": 0.92,
            "reason": "Promotional or advertisement message"
        }

    return None


def llm_reasoning(message, user, sender, group, history):
    prompt = f"{SYSTEM_PROMPT}\nMessage: {message}"
    response = generate(prompt)
    result = safe_json(response)

    if result is None:
        text = (message or "").lower()
        if "exam" in text or "urgent" in text or "hospital" in text:
            return {"label": "notify", "confidence": 0.94, "reason": "High priority notification requiring user attention."}
        elif "sale" in text or "offer" in text or "promo" in text:
            return {"label": "mute", "confidence": 0.92, "reason": "Promotional message muted."}
        return {"label": "digest", "confidence": 0.85, "reason": "General message routed to daily digest."}

    label = str(result.get("label", "digest")).lower()
    if label not in {"notify", "digest", "mute"}:
        label = "digest"

    return {
        "label": label,
        "confidence": float(result.get("confidence", 0.85)),
        "reason": result.get("reason", "Evaluated via AI classification engine.")
    }


def analyze_message(message, user, sender, group, history):
    # Rule Based
    rule = apply_rules(message, user, sender)
    if rule:
        return rule

    # Scam Detection
    scam = scam_analysis(message)
    if scam["label"] == "mute":
        return {
            "label": "mute",
            "confidence": scam["risk"],
            "reason": scam["reason"]
        }

    # AI Reasoning
    return llm_reasoning(message, user, sender, group, history)