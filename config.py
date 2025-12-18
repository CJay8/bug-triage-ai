"""Configuration file for environment variables and settings."""
import os
from pathlib import Path


class Config:
    """Application configuration."""
    
    # Model settings
    CLASSIFICATION_MODEL = os.getenv("CLASSIFICATION_MODEL", "facebook/bart-large-mnli")
    SENTIMENT_MODEL = os.getenv("SENTIMENT_MODEL", "distilbert-base-uncased-finetuned-sst-2-english")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    
    # Feature flags
    ENABLE_MOCK = os.getenv("BUG_AI_MOCK", "0") == "1"
    ENABLE_SENTIMENT = os.getenv("ENABLE_SENTIMENT", "1") == "1"
    ENABLE_SIMILARITY = os.getenv("ENABLE_SIMILARITY", "1") == "1"
    ENABLE_ASSIGNMENT = os.getenv("ENABLE_ASSIGNMENT", "1") == "1"
    
    # Thresholds
    CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.5"))
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.7"))
    
    # Paths
    BASE_DIR = Path(__file__).parent
    DATA_DIR = BASE_DIR / "data"
    LOGS_DIR = BASE_DIR / "logs"
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", str(LOGS_DIR / "bug_ai.log"))
    LOG_FORMAT_JSON = os.getenv("LOG_FORMAT_JSON", "0") == "1"
    
    # Performance
    BATCH_SIZE = int(os.getenv("BATCH_SIZE", "32"))
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", "4"))
    CACHE_ENABLED = os.getenv("CACHE_ENABLED", "1") == "1"
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist."""
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.LOGS_DIR.mkdir(exist_ok=True)


# Create directories on import
Config.create_directories()
