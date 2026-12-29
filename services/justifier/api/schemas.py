from pydantic import BaseModel
from typing import Optional


class Sentiment(BaseModel):
    negative: float
    neutral: float
    positive: float


class Metadata(BaseModel):
    source: str
    label: Optional[str] = None
    model_prediction: Optional[str] = None
    sentiment: Sentiment = None


class IngestRequest(BaseModel):
    meta: Metadata
    docs: list[str]


class TextRequest(BaseModel):
    text: str


class RetrievalRequest(BaseModel):
    query: str
    source: str
    document: Optional[str] = None
