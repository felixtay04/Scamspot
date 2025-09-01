from pydantic import BaseModel, Field, constr

TextStr = constr(strip_whitespace=True, min_length=1)

class PredictRequest(BaseModel):
    text: TextStr = Field(..., description="SMS or email body")

class PredictResponse(BaseModel):
    label: str
    confidence: float
