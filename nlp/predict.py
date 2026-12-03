"""Sentiment and urgency prediction pipeline.

Combines Hugging Face Transformer ('cardiffnlp/twitter-roberta-base-sentiment-latest')
with a fast scikit-learn TF-IDF + Logistic Regression baseline, complete with
graceful fallback handling and domain-specific urgency classification.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any
import joblib

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from data.preprocess import clean_text

logger = logging.getLogger(__name__)

ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "baseline_model.joblib"
TRANSFORMER_MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment-latest"

# High-priority urgency indicator phrases and terms
HIGH_URGENCY_KEYWORDS = {
    "legal action", "lawyer", "attorney", "sue", "lawsuit", "unauthorized",
    "fraud", "fraudulent", "stolen", "breach", "hack", "hacked", "police",
    "emergency", "immediately", "urgent", "safety hazard", "danger", "scam",
    "furious", "severe", "threat", "bank chargeback", "identity theft"
}

# Medium-priority urgency indicators
MEDIUM_URGENCY_KEYWORDS = {
    "refund", "broken", "damaged", "fail", "failed", "delay", "delayed",
    "late", "wrong item", "cancel", "cancelled", "dispute", "unacceptable",
    "terrible", "horrible", "missing", "overcharged", "poor service",
    "escalate", "defect", "defective", "waiting", "crash", "bug"
}

# Global singleton model holders for performance
_transformer_pipeline: Any | None = None
_transformer_checked: bool = False
_baseline_pipeline: Any | None = None


def get_baseline_model() -> Any:
    """Load or train the scikit-learn baseline model singleton."""
    global _baseline_pipeline
    if _baseline_pipeline is not None:
        return _baseline_pipeline

    if not MODEL_PATH.exists():
        logger.info("Baseline model artifact not found. Training baseline model now...")
        from ml.train import train_and_save_model
        train_and_save_model(MODEL_PATH)

    _baseline_pipeline = joblib.load(MODEL_PATH)
    return _baseline_pipeline


def get_transformer_pipeline() -> Any | None:
    """Attempt to load the Hugging Face transformer model singleton.
    
    Tries local cached files first for speed and offline resilience,
    then online if allowed, falling back gracefully to the baseline model.
    """
    global _transformer_pipeline, _transformer_checked
    if _transformer_checked:
        return _transformer_pipeline

    _transformer_checked = True

    # Check if disabled via environment
    if os.getenv("DISABLE_TRANSFORMER", "0").lower() in ("1", "true", "yes"):
        logger.info("Transformer disabled via DISABLE_TRANSFORMER env variable.")
        _transformer_pipeline = None
        return None

    try:
        from transformers import pipeline
        logger.info(f"Checking for cached transformer model: {TRANSFORMER_MODEL_NAME}")
        
        # 1. First attempt: Load from local cache with zero network overhead
        try:
            pipe = pipeline(
                "sentiment-analysis",
                model=TRANSFORMER_MODEL_NAME,
                tokenizer=TRANSFORMER_MODEL_NAME,
                top_k=None,
                device=-1,
                model_kwargs={"local_files_only": True}
            )
            _transformer_pipeline = pipe
            logger.info("Local cached transformer pipeline loaded successfully.")
            return _transformer_pipeline
        except Exception:
            logger.info("Model not found in local cache; attempting online fetch...")

        # 2. Second attempt: Online download if network is available
        pipe = pipeline(
            "sentiment-analysis",
            model=TRANSFORMER_MODEL_NAME,
            tokenizer=TRANSFORMER_MODEL_NAME,
            top_k=None,
            device=-1
        )
        _transformer_pipeline = pipe
        logger.info("Transformer pipeline downloaded and initialized successfully.")
    except Exception as exc:
        logger.warning(
            f"Could not load Hugging Face transformer model ({TRANSFORMER_MODEL_NAME}): {exc}. "
            "Falling back cleanly to scikit-learn TF-IDF baseline."
        )
        _transformer_pipeline = None

    return _transformer_pipeline


def compute_urgency(cleaned_text: str, sentiment: str, confidence: float) -> tuple[str, float]:
    """Calculate urgency category (High, Medium, Low) and numerical urgency score.

    Urgency logic incorporates sentiment classification, model confidence,
    and business-critical keyword flags.
    """
    cleaned_lower = cleaned_text.lower()

    # Determine keyword matches
    has_high_keyword = any(kw in cleaned_lower for kw in HIGH_URGENCY_KEYWORDS)
    has_med_keyword = any(kw in cleaned_lower for kw in MEDIUM_URGENCY_KEYWORDS)

    # Base score determined by sentiment and confidence
    if sentiment == "Negative":
        base_score = 0.45 + (confidence * 0.25)
    elif sentiment == "Neutral":
        base_score = 0.20 + (confidence * 0.10)
    else:  # Positive
        base_score = 0.05

    # Boost score for keyword occurrences
    keyword_boost = 0.0
    if has_high_keyword:
        keyword_boost += 0.35
    elif has_med_keyword:
        keyword_boost += 0.15

    urgency_score = min(1.0, base_score + keyword_boost)

    # Explicit urgency mapping rules
    if sentiment == "Positive" and not has_high_keyword:
        urgency_level = "Low"
    elif has_high_keyword or urgency_score >= 0.70:
        urgency_level = "High"
    elif has_med_keyword or urgency_score >= 0.35:
        urgency_level = "Medium"
    else:
        urgency_level = "Low"

    return urgency_level, round(urgency_score, 4)


def predict_with_transformer(text: str, cleaned: str) -> dict[str, Any] | None:
    """Perform sentiment inference using Hugging Face Transformer pipeline."""
    pipe = get_transformer_pipeline()
    if pipe is None:
        return None

    try:
        # Use first 512 characters to fit token limits comfortably
        results = pipe(text[:512])[0]
        # Sort by confidence descending
        top_prediction = max(results, key=lambda x: x["score"])
        raw_label = top_prediction["label"].lower()
        confidence = float(top_prediction["score"])

        label_map = {
            "negative": "Negative",
            "neutral": "Neutral",
            "positive": "Positive"
        }
        sentiment = label_map.get(raw_label, "Neutral")
        urgency_level, urgency_score = compute_urgency(cleaned, sentiment, confidence)

        return {
            "sentiment": sentiment,
            "confidence": round(confidence, 4),
            "urgency": urgency_level,
            "urgency_score": urgency_score,
            "model_used": "transformer"
        }
    except Exception as exc:
        logger.warning(f"Transformer inference encountered error: {exc}. Using baseline.")
        return None


def predict_with_baseline(cleaned: str) -> dict[str, Any]:
    """Perform sentiment inference using baseline scikit-learn pipeline."""
    model = get_baseline_model()
    # Predict probabilities for all classes
    probabilities = model.predict_proba([cleaned])[0]
    classes = list(model.classes_)
    max_idx = int(probabilities.argmax())
    sentiment = str(classes[max_idx])
    confidence = float(probabilities[max_idx])

    urgency_level, urgency_score = compute_urgency(cleaned, sentiment, confidence)

    return {
        "sentiment": sentiment,
        "confidence": round(confidence, 4),
        "urgency": urgency_level,
        "urgency_score": urgency_score,
        "model_used": "baseline_tfidf"
    }


def predict_sentiment(text: str, prefer_transformer: bool = True) -> dict[str, Any]:
    """Analyze customer complaint text and return sentiment, confidence, and urgency.

    Args:
        text: Raw customer complaint text.
        prefer_transformer: If True, attempts transformer model before baseline.

    Returns:
        Dictionary containing:
        - text: original text
        - cleaned_text: preprocessed text
        - sentiment: 'Positive' | 'Negative' | 'Neutral'
        - confidence: float between 0.0 and 1.0
        - urgency: 'High' | 'Medium' | 'Low'
        - urgency_score: float between 0.0 and 1.0
        - model_used: 'transformer' | 'baseline_tfidf'
    """
    raw_str = "" if text is None else str(text)
    cleaned = clean_text(raw_str)

    # Handle edge case: empty or whitespace-only text
    if not cleaned:
        return {
            "text": raw_str,
            "cleaned_text": "",
            "sentiment": "Neutral",
            "confidence": 0.0,
            "urgency": "Low",
            "urgency_score": 0.0,
            "model_used": "rule_based_fallback"
        }

    # Primary pipeline execution
    result = None
    if prefer_transformer:
        result = predict_with_transformer(raw_str, cleaned)

    if result is None:
        result = predict_with_baseline(cleaned)

    result["text"] = raw_str
    result["cleaned_text"] = cleaned
    return result
