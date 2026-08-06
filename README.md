# 📲 AI WhatsApp Notification Router

An intelligent **AI-powered WhatsApp Notification Router** built using **Python (FastAPI)**, **Hugging Face Transformers**, **OCR**, **Speech Recognition**, **HTML**, **CSS**, **JavaScript**, and **Bootstrap 5**.

The system automatically analyzes incoming WhatsApp messages—including **text messages**, **image posters/screenshots**, and **voice notes**—and intelligently decides whether the user should be:

- 🔔 **Notify** – Important enough to interrupt immediately
- 📰 **Digest** – Useful but can be shown later
- 🔕 **Mute** – Spam, advertisements, repetitive content, scams, or low-priority messages

Unlike traditional notification systems, this router makes **personalized decisions** based on:

- User preferences
- Sender trust
- Group importance
- Previous interactions
- Business accounts
- Mentions
- Scam detection
- Calendar events
- Medical emergencies
- Payment reminders

The project combines **Large Language Models (LLMs)**, **Vision Language Models (VLMs)**, **Optical Character Recognition (OCR)**, and **rule-based reasoning** to provide a robust multimodal notification routing system.

---

# ✨ Features

## 📝 Text Message Analysis

- AI-powered message understanding
- Context-aware notification routing
- Scam detection
- Keyword extraction
- Entity recognition
- Personalized decision making

---

## 🖼 Image Analysis

- OCR text extraction
- Poster understanding
- Screenshot analysis
- Caption generation
- Scam poster detection
- Event detection
- Advertisement filtering

---

## 🎤 Voice Note Analysis

- Automatic speech-to-text
- Language detection
- Voice transcription
- Urgency detection
- AI reasoning
- Notification routing

---

## 👤 Personalization Engine

- Learns user behavior
- Favorite categories
- Muted categories
- Trusted senders
- Important groups
- Engagement score
- Historical interactions

---

## 🛡 Scam Detection

Detects

- Phishing
- Fake payment requests
- OTP scams
- Fake delivery messages
- Lottery scams
- Investment fraud
- Business impersonation
- Dangerous links
- Social engineering attacks

---

## 🤖 AI Reasoning Engine

Uses Hugging Face models for intelligent reasoning and combines them with deterministic rules to improve reliability.

The system automatically prioritizes:

- Medical emergencies
- Payment deadlines
- Calendar reminders
- Direct mentions
- Family emergencies
- School notices
- Office meetings

while suppressing:

- Promotions
- Spam
- Repeated forwards
- Suspicious business messages
- Unsafe content

---

# 🚀 Notification Labels

| Label | Description |
|--------|-------------|
| 🔔 Notify | Immediate interruption required |
| 📰 Digest | Important but can wait |
| 🔕 Mute | Spam, scam, advertisement, or low-priority message |

---

# 🧠 AI Models Used

| Purpose | Model |
|----------|-------|
| Text Reasoning | Google Gemma / Llama / Mistral |
| Image Captioning | Salesforce BLIP |
| OCR | EasyOCR |
| Scam Detection | facebook/bart-large-mnli |
| Speech Recognition | OpenAI Whisper |
| Keyword Extraction | KeyBERT |
| Named Entity Recognition | spaCy |

---

# 🛠 Technologies Used

## Backend

- Python 3.11+
- FastAPI
- Uvicorn
- Pandas
- NumPy
- Pillow
- EasyOCR
- spaCy
- Transformers
- Torch

---

## Frontend

- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Font Awesome

---

## AI & Machine Learning

- Hugging Face Transformers
- BLIP
- Whisper
- BART
- KeyBERT
- spaCy NLP

---

## Database

- CSV Files
- SQLite (Optional)

---

# 📊 Supported Input Types

✅ Text Messages

✅ Image Posters

✅ Screenshots

✅ Documents (OCR)

✅ Voice Notes

✅ Business Messages

✅ Group Messages

✅ Direct Messages

---

# 🎯 Decision Workflow

Incoming Message

↓

Text / Image / Voice Detection

↓

AI Analysis

↓

OCR / Speech Recognition

↓

Scam Detection

↓

Personalization Engine

↓

Reasoning Engine

↓

Final Decision

↓

🔔 Notify

📰 Digest

🔕 Mute

---

# ⭐ Highlights

- Multimodal AI
- Personalized notification routing
- Hugging Face integration
- OCR + Speech Recognition
- Scam detection
- Explainable AI reasoning
- FastAPI REST APIs
- Interactive Bootstrap Dashboard
- CSV output generation
- Evaluation pipeline
- HackerRank Orchestrate compatible

---