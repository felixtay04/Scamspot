from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Any, List, Tuple
from .deps import get_model
from .schemas import PredictRequest, PredictResponse, TopWord
import joblib
import numpy as np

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

# ======================
# Load Binary Classifier (SMS vs Email)
# ======================
binary_saved = joblib.load("backend/model/saved_model/context_binary_classifier.pkl")
binary_pipeline = binary_saved["pipeline"]
binary_class_mapping = binary_saved["class_mapping"]

# ======================
# Load SMS and Email models
# ======================
sms_saved = joblib.load("backend/model/saved_model/message_scam_classifier.joblib")
sms_pipeline = sms_saved["pipeline"]
sms_class_mapping = sms_saved["class_mapping"]

email_saved = joblib.load("backend/model/saved_model/email_fraud_classifier_v2.joblib")
email_pipeline = email_saved["pipeline"]
email_class_mapping = email_saved["class_mapping"]

def predict_with_pipeline(pipeline, class_mapping, message: str, top_n: int = 5) -> Tuple[str, float, List[TopWord]]:
    """Predict scam label, probability, and extract top contributing words."""

    # Transform message through pipeline up to TF-IDF
    # Extract the classifier and the TF-IDF vectorizer
    clf = pipeline.named_steps['clf']
    tfidf = pipeline.named_steps['features'].named_transformers_['text'].named_steps['tfidf']

    # Get prediction
    pred_class_idx = pipeline.predict([message])[0]
    pred_class_name = class_mapping[pred_class_idx]

    # Get class probabilities
    proba = pipeline.predict_proba([message])[0][pred_class_idx]
    #proba_dict = {class_mapping[i]: round(float(p), 4) for i, p in enumerate(proba)}

    # Get TF-IDF vector for this message
    X_tfidf = tfidf.transform(pipeline.named_steps['features'].transform([message])[:, 0])
    # Get feature names
    feature_names = np.array(tfidf.get_feature_names_out())
    # Get coefficients for the predicted class
    class_coef = clf.coef_[pred_class_idx]

    # Compute contribution (coef * TF-IDF value)
    contributions = X_tfidf.toarray()[0] * class_coef

    # Get top N contributing words
    top_idx = contributions.argsort()[::-1][:top_n]
    top_words = [
        TopWord(word=feature_names[i], contribution=round(float(contributions[i]), 4))
        for i in top_idx if contributions[i] != 0
    ]

    return pred_class_name, round(float(proba), 4), top_words


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, model: Any = Depends(get_model)):
    try:
        # Step 1: Determine context (SMS or Email)
        context_idx = binary_pipeline.predict([payload.text])[0]
        context = binary_class_mapping[context_idx]

        # Step 2: Choose correct model
        if context == "SMS":
            pred, confidence, top_words = predict_with_pipeline(sms_pipeline, sms_class_mapping, payload.text)
        else:
            pred, confidence, top_words = predict_with_pipeline(email_pipeline, email_class_mapping, payload.text)

        return PredictResponse(
            context=context,
            label=pred,
            confidence=confidence,
            top_words=top_words
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {e}")
