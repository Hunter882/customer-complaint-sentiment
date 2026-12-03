"""Data engineering and preprocessing package for Customer Complaint Sentiment Detection."""
import sys
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from data.preprocess import clean_text

__all__ = ["clean_text"]
