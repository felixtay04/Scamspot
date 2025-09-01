from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Any, List
from .deps import get_model
from .schemas import PredictRequest, PredictResponse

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

@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, model: Any = Depends(get_model)):
    try:
        pred = model.predict([payload.text])[0]
        proba = model.predict_proba([payload.text])[0]
        classes: List[str] = list(model.classes_)  # type: ignore[attr-defined]
        confidence = float(proba[classes.index(pred)])
        return PredictResponse(label=str(pred), confidence=confidence)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {e}")
