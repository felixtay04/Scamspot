from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Tuple
from app.schemas import PredictRequest, PredictResponse, TopWord
import joblib
import numpy as np
from lime.lime_text import LimeTextExplainer
from pathlib import Path
import os
import re, nltk
from sklearn.base import BaseEstimator, TransformerMixin
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded
from fastapi.responses import JSONResponse
from fastapi import Request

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
    return {"ok": True}

# Shim to load pickles that reference __main__.TextPreprocessor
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

# Path to .../app/saved_model relative to this file
HERE = Path(__file__).resolve().parent        # app
MODEL_DIR = HERE / "saved_model"

BIN_PATH   = os.getenv("MODEL_PATH_ROUTER", str(MODEL_DIR / "context_binary_classifier.pkl"))
SMS_PATH   = os.getenv("MODEL_PATH_SMS",    str(MODEL_DIR / "message_scam_classifier.joblib"))
EMAIL_PATH = os.getenv("MODEL_PATH_EMAIL",  str(MODEL_DIR / "email_fraud_classifier_v2.joblib"))

# Hold models globally
binary_pipeline = None
binary_class_mapping = None
sms_pipeline = None
sms_class_mapping = None
email_pipeline = None
email_class_mapping = None

def load_models_once():
    global binary_pipeline, binary_class_mapping, sms_pipeline, sms_class_mapping, email_pipeline, email_class_mapping
    if binary_pipeline is not None:
        return  # already loaded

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


def predict_with_pipeline_sms(pipeline, class_mapping, message: str, top_n: int = 5):
    # Predict + confidence (robust to {0,2} labels)
    pred_raw = pipeline.predict([message])[0]
    probas = pipeline.predict_proba([message])[0]
    confidence = _confidence_for_pred(pipeline, pred_raw, probas)

    # Human label
    pred_name = class_mapping[pred_raw] if isinstance(class_mapping, dict) else class_mapping[pred_raw]

    # Steps
    preprocess = pipeline.named_steps.get('preprocess')
    tfidf = pipeline.named_steps['tfidf']
    clf = pipeline.named_steps['clf']

    # Use the SAME preprocessing as training
    cleaned = preprocess.transform([message]) if preprocess is not None else [message]
    X = tfidf.transform(cleaned)                        # shape (1, n_features)
    feature_names = np.array(tfidf.get_feature_names_out())

    # Coefs: handle binary vs multiclass safely
    coefs = clf.coef_
    if coefs.ndim == 1:
        coefs = coefs.reshape(1, -1)
    classes = clf.classes_

    if coefs.shape[0] == 1:
        # Binary LR stores one row (direction towards classes_[1])
        coef_row = coefs[0].copy()
        # If the predicted class is classes_[0], flip the sign so positive = evidence for the prediction
        if pred_raw == classes[0]:
            coef_row = -coef_row
    else:
        # Multiclass: pick the row for the predicted class
        idx = int(np.where(classes == pred_raw)[0][0])
        coef_row = coefs[idx]

    # Per-feature contribution toward the predicted class
    contrib = X.toarray()[0] * coef_row

    # Take the strongest positive pushes toward the prediction
    top_idx = np.argsort(contrib)[::-1]
    top_pairs = [(feature_names[i], float(contrib[i])) for i in top_idx if contrib[i] > 0][:top_n]

    return pred_name, round(float(confidence), 4), top_pairs


def predict_with_pipeline_email(pipeline, class_mapping, message: str, top_n: int = 5) -> Tuple[str, float, List[Tuple[str, float]]]:
    pred_raw = pipeline.predict([message])[0]
    probas = pipeline.predict_proba([message])[0]
    confidence = _confidence_for_pred(pipeline, pred_raw, probas)
    pred_class = class_mapping[pred_raw]

    top_words: List[Tuple[str,float]] = []
    try:
        exp = email_explainer.explain_instance(message, pipeline.predict_proba, num_features=top_n, num_samples=10000)
        top_words = [(word, float(weight)) for word, weight in exp.as_list()[:top_n]]
    except Exception:
        top_words = []

    return pred_class, round(confidence,4), top_words


# Create Limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

# Handle rate limit exceeded
@app.exception_handler(RateLimitExceeded)
def rate_limit_handler(request, exc):
    return JSONResponse(
        status_code=429,
        content={"error": "Too many requests. Please try again later."}
    )


@app.post("/predict", response_model=PredictResponse)
@limiter.limit("15/minute")
def predict(request: Request,payload: PredictRequest):
    load_models_once()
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
