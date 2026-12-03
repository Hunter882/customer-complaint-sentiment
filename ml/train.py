"""Training script for baseline TF-IDF + Logistic Regression model.

Trains on representative customer complaint data, evaluates with
stratified validation, prints F1-score and classification reports,
and serializes the trained pipeline for fast offline or fallback inference.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from data.preprocess import clean_text

# Default path for serialized baseline model
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "baseline_model.joblib"

# Representative curated dataset covering realistic customer complaint scenarios
SAMPLE_DATA = [
    # Negative complaints (varying urgency & issue types)
    ("I am absolutely furious! My account was debited twice and customer care hung up on me.", "Negative"),
    ("My package was stolen or lost. It's been two weeks with zero updates. Terrible service!", "Negative"),
    ("Unauthorized transaction on my card for $450! This is fraudulent. Block my card immediately!", "Negative"),
    ("The item arrived completely shattered and unusable. I demand an immediate refund or I will sue.", "Negative"),
    ("Your customer support is completely useless. Waited 4 hours on hold with no resolution.", "Negative"),
    ("My flight was cancelled without notice and no one is helping at the desk. Unacceptable!", "Negative"),
    ("The subscription auto-renewed after I cancelled it 3 weeks ago. Give me my money back.", "Negative"),
    ("System is completely down during business hours. We are losing clients every minute!", "Negative"),
    ("I was promised a replacement last Monday. Still nothing. Extremely disappointed.", "Negative"),
    ("The technician never showed up for the appointment. Wasted my entire day waiting.", "Negative"),
    ("Security breach! Someone accessed my account from another country without two-factor prompt.", "Negative"),
    ("Food was delivered 2 hours late and cold. The driver was rude. Never ordering again.", "Negative"),
    ("The product broke on the second day of use. Cheap quality, total scam.", "Negative"),
    ("App crashes every single time I try to transfer money. Fix this bug immediately.", "Negative"),
    ("Hidden fees were added to my monthly invoice without any explanation or consent.", "Negative"),
    ("Extremely slow response time. Sent 5 emails over the past week and got no response.", "Negative"),
    ("I am consulting my lawyer regarding your company's refusal to honor the warranty.", "Negative"),
    ("The return label provided does not work. Post office rejected it. Horrible experience.", "Negative"),
    ("Charged for services that were never provided. This is complete dishonesty.", "Negative"),
    ("Customer service agent was extremely condescending and refused to escalate to a manager.", "Negative"),

    # Neutral inquiries / status checks
    ("Could you please provide the tracking number for order #98214?", "Neutral"),
    ("I would like to inquire about the terms of the annual subscription renewal.", "Neutral"),
    ("What are the working hours for your branch located in downtown Chicago?", "Neutral"),
    ("How do I update my billing address on the customer profile portal?", "Neutral"),
    ("Can I change my delivery time window for tomorrow morning?", "Neutral"),
    ("Please confirm whether my payment from yesterday was successfully processed.", "Neutral"),
    ("What payment methods are supported for international clients?", "Neutral"),
    ("I submitted an inquiry yesterday and am just checking on the ticket status #4412.", "Neutral"),
    ("Does your enterprise plan support SAML single sign-on authentication?", "Neutral"),
    ("Are your services available on public holidays or weekends?", "Neutral"),
    ("Where can I find the official documentation and API changelog for version 2.0?", "Neutral"),
    ("Could you clarify the difference between standard shipping and express delivery?", "Neutral"),
    ("I need a copy of the VAT receipt for my recent order in PDF format.", "Neutral"),
    ("Is it possible to add an additional user seat to our team workspace?", "Neutral"),
    ("What is the return policy window for items purchased during the holiday sale?", "Neutral"),

    # Positive feedback & resolved cases
    ("Thank you so much! Sarah from customer support resolved my refund in five minutes.", "Positive"),
    ("The replacement arrived earlier than expected and in perfect condition. Great job!", "Positive"),
    ("Super impressed with how quickly your technical team fixed the outage. Bravo!", "Positive"),
    ("The updated interface is intuitive, fast, and very pleasant to use. Well done team!", "Positive"),
    ("I appreciate the courteous and prompt assistance from your chat agent yesterday.", "Positive"),
    ("Package arrived ahead of schedule, beautifully packaged and exactly as advertised.", "Positive"),
    ("Fantastic service! The technician was punctual, knowledgeable, and very polite.", "Positive"),
    ("Had an issue with my login, but your team sorted it out immediately. Thank you!", "Positive"),
    ("Best customer support experience I have had in a long time. Highly recommended!", "Positive"),
    ("The product quality exceeded all our expectations. We will definitely order again.", "Positive"),
    ("Quick, efficient, and hassle-free return process. Really appreciate the great care.", "Positive"),
    ("Wonderful experience throughout. The onboarding specialist was extremely helpful.", "Positive"),
    ("I was worried about the delivery, but everything arrived safely and on time. Excellent!", "Positive"),
    ("Outstanding professionalism from your billing department in resolving my question.", "Positive"),
    ("Loved the quick turnaround on our custom request. Keep up the phenomenal work!", "Positive"),
]


def build_pipeline() -> Pipeline:
    """Construct TF-IDF + Logistic Regression pipeline."""
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=2500,
            sublinear_tf=True,
            token_pattern=r"(?u)\b\w+\b"
        )),
        ("classifier", LogisticRegression(
            C=1.5,
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        ))
    ])


def train_and_save_model(model_save_path: Path | str = MODEL_PATH) -> dict[str, float]:
    """Train the baseline sentiment classification model and persist to disk.

    Args:
        model_save_path: Destination path for serialized joblib pipeline.

    Returns:
        Dictionary of evaluation metrics (f1_macro, f1_weighted).
    """
    save_path = Path(model_save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)

    texts, labels = zip(*SAMPLE_DATA)
    cleaned_texts = [clean_text(t) for t in texts]

    x_train, x_val, y_train, y_val = train_test_split(
        cleaned_texts, labels, test_size=0.25, random_state=42, stratify=labels
    )

    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)

    y_pred = pipeline.predict(x_val)
    f1_macro = float(f1_score(y_val, y_pred, average="macro"))
    f1_weighted = float(f1_score(y_val, y_pred, average="weighted"))

    report = classification_report(y_val, y_pred, digits=4)
    print("=" * 60)
    print("Baseline Model Training Complete")
    print("=" * 60)
    print(f"Validation F1 (Macro):    {f1_macro:.4f}")
    print(f"Validation F1 (Weighted): {f1_weighted:.4f}")
    print("\nClassification Report:")
    print(report)
    print("=" * 60)

    # Serialize pipeline
    joblib.dump(pipeline, save_path)
    print(f"Model saved successfully to: {save_path.resolve()}\n")

    return {
        "f1_macro": f1_macro,
        "f1_weighted": f1_weighted
    }


if __name__ == "__main__":
    train_and_save_model()
