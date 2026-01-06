# Veritas-Live NIP Engine

This project is the News Intelligence Profiling (NIP) Engine for Veritas-Live.

## How to Run

1. Install requirements:
```
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

2. Start the server:
```
uvicorn app.main:app --reload
```

3. API Endpoint:
POST `/v1/analyze-news`