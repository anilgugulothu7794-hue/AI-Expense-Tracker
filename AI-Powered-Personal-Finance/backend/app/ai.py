import os
import re
import joblib
import numpy as np
from datetime import date, timedelta
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ml_models", "expense_classifier.pkl")

TRAIN_TEXT = [
    "zomato food restaurant biryani swiggy lunch dinner pizza",
    "uber ola taxi bus train metro petrol fuel travel",
    "amazon flipkart clothes shoes shopping mall purchase",
    "electricity bill water bill gas recharge internet mobile",
    "movie netflix prime entertainment game",
    "college books course education fees",
    "hospital medicine doctor pharmacy healthcare",
]
TRAIN_LABELS = ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Education", "Healthcare"]

def get_model():
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=1000))
    ])
    model.fit(TRAIN_TEXT, TRAIN_LABELS)
    joblib.dump(model, MODEL_PATH)
    return model

def categorize(text):
    return get_model().predict([text])[0]

def parse_natural_language(text):
    amount_match = re.search(r"(?:₹|rs\.?|inr)?\s*([0-9]+(?:\.[0-9]+)?)", text.lower())
    amount = float(amount_match.group(1)) if amount_match else None

    lower = text.lower()
    tx_date = date.today()
    if "yesterday" in lower:
        tx_date -= timedelta(days=1)

    category = categorize(text)
    return {"amount": amount, "category": category, "date": tx_date.isoformat()}

def predict_next_month(expenses):
    if len(expenses) < 2:
        return None
    values = np.array(expenses, dtype=float)
    x = np.arange(1, len(values) + 1)
    coef = np.polyfit(x, values, 1)
    return round(float(np.polyval(coef, len(values) + 1)), 2)

def anomaly(expenses):
    if len(expenses) < 4:
        return {"anomaly": False, "message": "Need at least 4 expense values."}
    values = np.array(expenses, dtype=float)
    mean = values.mean()
    std = values.std()
    current = values[-1]
    unusual = bool(std > 0 and abs(current - mean) > 2 * std)
    return {"anomaly": unusual, "current": float(current), "average": round(float(mean), 2)}
