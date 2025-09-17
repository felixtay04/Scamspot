from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Tuple
from schemas import PredictRequest, PredictResponse, TopWord
import joblib
import numpy as np
from lime.lime_text import LimeTextExplainer
from pathlib import Path
import os
app = FastAPI(title="Spot-Scam API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

# Shim to load pickles that reference __main__.TextPreprocessor
import re, nltk
from sklearn.base import BaseEstimator, TransformerMixin

try:
    from nltk.stem import WordNetLemmatizer
    from nltk.corpus import stopwords
    _lemmatizer = WordNetLemmatizer()
    _stop_words = set(stopwords.words("english"))

    def _clean_and_lemmatize(text: str) -> str:
        text = text.lower()
        text = re.sub(r"\n", " ", text)
        text = re.sub(r"https?://\S+", "url", text)
        text = re.sub(r"\d{5,}", "number", text)
        text = re.sub(r"[^a-z0-9£$€\s]", "", text)
        tokens = nltk.word_tokenize(text)
        tokens = [_lemmatizer.lemmatize(t) for t in tokens if t not in _stop_words]
        return " ".join(tokens)

except Exception:
    # Fallback if NLTK data isn't available: keep a lightweight cleaner
    def _clean_and_lemmatize(text: str) -> str:
        text = text.lower()
        text = re.sub(r"\n", " ", text)
        text = re.sub(r"https?://\S+", "url", text)
        text = re.sub(r"\d{5,}", "number", text)
        text = re.sub(r"[^a-z0-9£$€\s]", "", text)
        return text

class TextPreprocessor(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None): return self
    def transform(self, X):   return [_clean_and_lemmatize(t) for t in X]

import __main__
setattr(__main__, "TextPreprocessor", TextPreprocessor)
# end shim 
import numpy as np

def _confidence_for_pred(pipeline, pred_raw, probas) -> float:
    """Return P(pred_raw | x) by aligning to clf.classes_; fallback to max(probas)."""
    try:
        clf = pipeline.named_steps['clf']
        classes = getattr(clf, 'classes_', None)
        if classes is not None:
            classes = np.array(classes)
            idx = np.where(classes == pred_raw)[0][0]  # raises if not found
            return float(probas[idx])
    except Exception:
        pass
    return float(np.max(probas))

# Path to backend/detector/model/saved_model/
HERE = Path(__file__).resolve()
BACKEND_DIR = HERE.parents[1]                 # backend/detector
MODEL_DIR = BACKEND_DIR / "model" / "saved_model"

# Allow override via env vars, fallback to local files
BIN_PATH   = os.getenv("MODEL_PATH_ROUTER", str(MODEL_DIR / "context_binary_classifier.pkl"))
SMS_PATH   = os.getenv("MODEL_PATH_SMS",    str(MODEL_DIR / "message_scam_classifier.joblib"))
EMAIL_PATH = os.getenv("MODEL_PATH_EMAIL",  str(MODEL_DIR / "email_fraud_classifier_v2.joblib"))

# ======================
# Load Binary Classifier (SMS vs Email)
# ======================
binary_saved = joblib.load(BIN_PATH)
binary_pipeline = binary_saved["pipeline"]
binary_class_mapping = binary_saved["class_mapping"]

# ======================
# Load SMS and Email models
# ======================
sms_saved    = joblib.load(SMS_PATH)
sms_pipeline = sms_saved["pipeline"]
sms_class_mapping = sms_saved["class_mapping"]

email_saved  = joblib.load(EMAIL_PATH)
email_pipeline = email_saved["pipeline"]
email_class_mapping = email_saved["class_mapping"]

# LIME Explainer for Email
email_explainer = LimeTextExplainer(class_names=list(email_class_mapping.values()))

# Compute max probability and resolve label name
def _resolve_label_name(pred_raw, class_mapping):
    """
    Return a display label regardless of how class_mapping is stored.
    Supports dict[int->str], dict[str->int], list/tuple[str].
    """
    if isinstance(class_mapping, dict):
        # int -> str
        if pred_raw in class_mapping:
            return class_mapping[pred_raw]
        # str -> int (mapping is reversed)
        if isinstance(pred_raw, str):
            return pred_raw
        # fallback
        return str(pred_raw)
    if isinstance(class_mapping, (list, tuple)):
        try:
            return class_mapping[int(pred_raw)]
        except Exception:
            return str(pred_raw)
    return str(pred_raw)

def predict_with_pipeline_sms(
    pipeline, class_mapping, message: str, top_n: int = 5
) -> Tuple[str, float, List[Tuple[str, float]]]:
    pred_raw = pipeline.predict([message])[0]
    probas = pipeline.predict_proba([message])[0]

    # safer confidence lookup
    confidence = _confidence_for_pred(pipeline, pred_raw, probas)

    pred_class_name = (
        class_mapping[pred_raw]
        if isinstance(class_mapping, dict)
        else class_mapping[pred_raw]
    )

    pairs: List[Tuple[str, float]] = []
    try:
        explainer = LimeTextExplainer(
            class_names=list(class_mapping.values())
            if isinstance(class_mapping, dict)
            else list(class_mapping)
        )
        exp = explainer.explain_instance(message, pipeline.predict_proba, num_features=top_n)
        pairs = [(w, float(score)) for (w, score) in exp.as_list()[:top_n]]
    except Exception:
        pairs = []

    return pred_class_name, round(confidence, 4), pairs


def predict_with_pipeline_email(
    pipeline, class_mapping, message: str, top_n: int = 5
) -> Tuple[str, float, List[Tuple[str, float]]]:
    pred_raw = pipeline.predict([message])[0]
    probas = pipeline.predict_proba([message])[0]

    confidence = _confidence_for_pred(pipeline, pred_raw, probas)

    pred_class_name = (
        class_mapping[pred_raw]
        if isinstance(class_mapping, dict)
        else class_mapping[pred_raw]
    )

    pairs: List[Tuple[str, float]] = []
    try:
        exp = email_explainer.explain_instance(message, pipeline.predict_proba, num_features=top_n)
        pairs = [(w, float(score)) for (w, score) in exp.as_list()[:top_n]]
    except Exception:
        pairs = []

    return pred_class_name, round(confidence, 4), pairs


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest):
    try:
        # Router: 0 = Email, 1 = SMS (per your training)
        context_idx = binary_pipeline.predict([payload.text])[0]
        context = binary_class_mapping[context_idx]  # "Email" or "SMS"

        if context == "SMS":
            pred, confidence, pairs = predict_with_pipeline_sms(
                sms_pipeline, sms_class_mapping, payload.text
            )
        else:
            pred, confidence, pairs = predict_with_pipeline_email(
                email_pipeline, email_class_mapping, payload.text
            )

        return PredictResponse(
            label=pred,
            confidence=confidence,
            top_words=[TopWord(word=w, contribution=c) for (w, c) in pairs],
            context=context,  # ← new
        )
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")
