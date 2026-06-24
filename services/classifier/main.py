import json
import pickle
from fastapi import FastAPI
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from pydantic import BaseModel
import nltk

app = FastAPI(
    title="Classification API",
    description="API for classifying text and analyzing sentiment.",
    version="1.0.0"
)


class TextRequest(BaseModel):
    text: str


@app.on_event("startup")
def load_models():
    nltk.download('punkt', quiet=True)
    nltk.download('vader_lexicon', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('punkt_tab', quiet=True)
    config = json.load(open('config/config.json', 'r'))
    model_path = config['models']['pipeline']
    global model
    model = pickle.load(open(model_path, 'rb'))
    global analyzer
    analyzer = SentimentIntensityAnalyzer()


@app.post("/predict")
def predict(req: TextRequest):
    text = req.text
    proba = model.predict_proba([text])
    label = "suicidal" if proba[0][1] > 0.5 else "non-suicidal"
    return {
        "text": text,
        "label": label,
        "probabilities": f"{(100*2*abs(proba[0][1]-0.5)).round(2)}%"
    }


@app.post("/analyze_text")
def analyze(req: TextRequest):
    text = req.text
    preprocessed_text = model.named_steps["preprocessor"].transform([text])
    sentiment = analyzer.polarity_scores(preprocessed_text[0])
    length = len(preprocessed_text[0].split())
    sentiment_score = model.named_steps["features"].get_sentiment(preprocessed_text)[0]
    keywords = model.named_steps["features"].get_keywords(preprocessed_text)

    return {
        "text": text,
        "negative_sentiment": sentiment['neg'],
        "neutral_sentiment": sentiment['neu'],
        "positive_sentiment": sentiment['pos'],
        "compound_sentiment": sentiment['compound'],
        "adjusted_compound_sentiment": sentiment_score,
        "keywords": keywords,
        "length": length
    }
