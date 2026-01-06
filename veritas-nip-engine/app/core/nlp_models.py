import spacy
from transformers import pipeline

# Load HuggingFace pipelines
sentiment_pipeline = pipeline("sentiment-analysis", model="ProsusAI/finbert")
authenticity_pipeline = pipeline("text-classification", model="bert-base-uncased")

# Load spaCy NER model
ner_model = spacy.load("en_core_web_sm")

def analyze_sentiment(text: str) -> str:
    result = sentiment_pipeline(text[:512])[0]
    return result['label']

def analyze_authenticity(text: str) -> str:
    result = authenticity_pipeline(text[:512])[0]
    return result['label']

def extract_entities(text: str) -> list:
    doc = ner_model(text)
    return list(set([ent.text for ent in doc.ents if ent.label_ in ["PERSON", "ORG", "GPE", "LOC", "EVENT"]]))