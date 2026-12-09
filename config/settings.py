from pathlib import Path


# ==========================================
# REPERTOIRES DU PROJET
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REFERENCES_DIR = DATA_DIR / "references"
SPLITS_DIR = DATA_DIR / "splits"

PROMPTS_DIR = BASE_DIR / "prompts"

RESULTS_DIR = BASE_DIR / "evaluation" / "results"


# ==========================================
# CONFIGURATION OLLAMA
# ==========================================

OLLAMA_HOST = "http://localhost:11434"


# ==========================================
# MODELES LLM
# ==========================================

DEFAULT_MODEL = "qwen3.5:4b-q4_K_M"

ALTERNATIVE_MODEL = "qwen2.5:7b-instruct-q4_K_M"

FALLBACK_MODEL = "qwen3:4b-instruct"


# ==========================================
# PARAMETRES DE GENERATION
# ==========================================

TEMPERATURE = 0.1

CONTEXT_LENGTH = 4096

THINKING = False


# ==========================================
# PARAMETRES DE SEGMENTATION
# ==========================================

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 100


# ==========================================
# LANGUE PRINCIPALE
# ==========================================

LANGUAGE = "fr"


PROMPT_STRATEGY = "few-shot"

NUM_PREDICT = 1024

SEED = 42