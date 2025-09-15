from pydantic import BaseModel, Field, constr
from typing import List

TextStr = constr(strip_whitespace=True, min_length=1)

class PredictRequest(BaseModel):
    text: TextStr = Field(..., description="SMS or email body")

class TopWord(BaseModel):
    word: str
    contribution: float

class PredictResponse(BaseModel):
    context: str            # "SMS" or "Email"
    label: str              # "Ham/Legitimate", "Spam", Scam" 
    confidence: float       # Probability of prediction
    top_words: List[TopWord]
