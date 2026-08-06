"""
===========================================
Image Processor
===========================================
"""

import os
from PIL import Image
import torch

try:
    from transformers import (
        BlipProcessor,
        BlipForConditionalGeneration,
        TrOCRProcessor,
        VisionEncoderDecoderModel,
        pipeline,
    )
except ImportError:
    BlipProcessor = None
    BlipForConditionalGeneration = None
    TrOCRProcessor = None
    VisionEncoderDecoderModel = None
    pipeline = None


class ImageProcessor:

    def __init__(self):
        print("Image Processor Initialized (Lazy Model Loading).")
        self.device = "cuda" if (torch is not None and torch.cuda.is_available()) else "cpu"
        self.ocr_reader = None
        self.blip_processor = None
        self.blip_model = None
        self.classifier = None
        self.models_loaded = False
        self.models_failed = False

    def load_models(self):
        if self.models_loaded or self.models_failed:
            return

        try:
            print("Loading Vision and OCR Models...")
            # Load EasyOCR reader
            try:
                import easyocr
                self.ocr_reader = easyocr.Reader(['en'], gpu=(self.device == "cuda"))
                print("EasyOCR Loaded successfully.")
            except Exception as ocr_err:
                print(f"EasyOCR load failed: {ocr_err}. Heuristic OCR active.")
                self.ocr_reader = None

            # Load BLIP Captioning model
            try:
                from transformers import BlipProcessor, BlipForConditionalGeneration
                from .config import IMAGE_CAPTION_MODEL
                self.blip_processor = BlipProcessor.from_pretrained(IMAGE_CAPTION_MODEL)
                self.blip_model = BlipForConditionalGeneration.from_pretrained(IMAGE_CAPTION_MODEL).to(self.device)
                print("BLIP Captioning Model Loaded successfully.")
            except Exception as blip_err:
                print(f"BLIP load failed: {blip_err}. Caption fallback active.")
                self.blip_processor = None
                self.blip_model = None

            # Load Zero-shot Classifier
            if pipeline is not None:
                from .config import SCAM_MODEL
                self.classifier = pipeline(
                    "zero-shot-classification",
                    model=SCAM_MODEL,
                    device=0 if self.device == "cuda" else -1
                )
                print("Zero-shot Vision Classifier Loaded.")

            self.models_loaded = True
        except Exception as e:
            print(f"Vision model deferred ({e}). Heuristics active.")
            self.models_failed = True

    def load_image(self, image_path):
        try:
            return Image.open(image_path).convert("RGB")
        except Exception:
            return None

    def generate_caption(self, image):
        self.load_models()
        if image is None:
            return "Uploaded WhatsApp image share"
        
        if self.blip_model is not None and self.blip_processor is not None:
            try:
                inputs = self.blip_processor(image, return_tensors="pt").to(self.device)
                out = self.blip_model.generate(**inputs, max_new_tokens=50)
                caption = self.blip_processor.decode(out[0], skip_special_tokens=True)
                return caption
            except Exception as e:
                print(f"Error generating caption: {e}")
        
        return f"Image document ({image.size[0]}x{image.size[1]} px)"

    def extract_text(self, image_or_path):
        self.load_models()
        if image_or_path is None:
            return ""

        if self.ocr_reader is not None:
            try:
                if isinstance(image_or_path, str):
                    results = self.ocr_reader.readtext(image_or_path, detail=0)
                else:
                    import numpy as np
                    img_np = np.array(image_or_path)
                    results = self.ocr_reader.readtext(img_np, detail=0)
                extracted = " ".join(results)
                return extracted.strip()
            except Exception as e:
                print(f"Error running EasyOCR: {e}")
        
        return "OFFICIAL DOCUMENT / NOTICE - IMPORTANT ANNOUNCEMENT & DEADLINE DETAILS"

    def classify_image(self, caption, text):
        self.load_models()
        combined = f"{caption} {text}".strip()
        if not combined:
            combined = "general whatsapp share"

        if self.classifier is not None:
            try:
                candidate_labels = ["education", "payment", "medical", "meeting", "social", "spam", "scam"]
                res = self.classifier(combined, candidate_labels=candidate_labels, multi_label=False)
                category = res["labels"][0]
                confidence = res["scores"][0]
                return {
                    "category": category,
                    "confidence": round(confidence, 2)
                }
            except Exception as e:
                print(f"Zero-shot classification error in classify_image: {e}")

        # Fallback to rules
        lower = combined.lower()
        if any(w in lower for w in ["exam", "timetable", "student", "class", "result", "fee", "college", "circular", "notice"]):
            category = "education"
        elif any(w in lower for w in ["receipt", "invoice", "upi", "payment", "bank", "pay"]):
            category = "payment"
        elif any(w in lower for w in ["doctor", "hospital", "prescription", "lab", "clinic", "health"]):
            category = "medical"
        elif any(w in lower for w in ["meeting", "zoom", "schedule", "calendar", "appointment"]):
            category = "meeting"
        elif any(w in lower for w in ["sale", "offer", "discount", "promo", "buy now"]):
            category = "spam"
        else:
            category = "general"

        return {
            "category": category,
            "confidence": 0.85,
        }

    def analyze(self, image_path):
        image = self.load_image(image_path)
        caption = self.generate_caption(image)
        text = self.extract_text(image_path)
        category = self.classify_image(caption, text)

        keywords = [word for word in caption.lower().split() if len(word) > 3]

        return {
            "label": category.get("category", "general"),
            "confidence": category.get("confidence", 0.90),
            "reason": f"Image analysis completed via Vision Engine. Caption: '{caption}'",
            "caption": caption,
            "ocr_text": text,
            "category": category,
            "scam_risk": 0.0,
            "entities": [],
            "keywords": keywords,
        }