"""NLP and Transformer inference package for Customer Complaint Sentiment Detection."""
import sys
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from nlp.predict import compute_urgency, predict_sentiment

__all__ = ["predict_sentiment", "compute_urgency"]
