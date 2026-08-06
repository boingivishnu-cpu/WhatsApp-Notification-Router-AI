from pathlib import Path

# ===============================
# Project Paths
# ===============================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset"
OUTPUT_DIR = BASE_DIR / "outputs"
LOG_DIR = BASE_DIR / "logs"
MODEL_DIR = BASE_DIR / "models"

OUTPUT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)

# ===============================
# CSV Files
# ===============================


MESSAGES_CSV = DATASET_DIR / "messages.csv"
USERS_CSV = DATASET_DIR / "users.csv"
GROUPS_CSV = DATASET_DIR / "groups.csv"
BUSINESSES_CSV = DATASET_DIR / "businesses.csv"
INTERACTIONS_CSV = DATASET_DIR / "interactions.csv"

OUTPUT_CSV = DATASET_DIR / "output.csv"

# ===============================
# Hugging Face Models
# ===============================

TEXT_MODEL = "facebook/bart-large-mnli"

EMBEDDING_MODEL = "BAAI/bge-base-en-v1.5"

IMAGE_CAPTION_MODEL = "Salesforce/blip-image-captioning-base"

OCR_MODEL = "microsoft/trocr-base-printed"

VOICE_MODEL = "openai/whisper-tiny"

SCAM_MODEL = "facebook/bart-large-mnli"

# ===============================
# Routing Labels
# ===============================

NOTIFY = "notify"
DIGEST = "digest"
MUTE = "mute"

# ===============================
# Confidence Thresholds
# ===============================

NOTIFY_THRESHOLD = 0.85
DIGEST_THRESHOLD = 0.55

# ===============================
# Logging
# ===============================

LOG_FILE = LOG_DIR / "log.txt"

# ===============================
# Database
# ===============================

DATABASE_URL = f"sqlite:///{BASE_DIR}/router.db"

# ===============================
# API
# ===============================

HOST = "127.0.0.1"
PORT = 8000