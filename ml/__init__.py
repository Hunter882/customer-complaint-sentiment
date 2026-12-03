"""Machine Learning (Baseline Model) package for Customer Complaint Sentiment Detection."""
import sys
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.train import train_and_save_model

__all__ = ["train_and_save_model"]
