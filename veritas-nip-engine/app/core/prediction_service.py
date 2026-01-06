import random

def predict_impact(entities: list) -> dict:
    return {
        "Stock Market": random.choice(["Bullish 📈", "Bearish 📉", "Neutral"]),
        "Gold": random.choice(["Bullish 📈", "Bearish 📉", "Neutral"]),
        "Politics": random.choice(["Stable", "Unstable"])
    }

def profile_author(author: str) -> dict:
    return {
        "credibility_score": random.randint(60, 90),
        "bias_tendency": random.choice(["Economic Left", "Economic Right", "Neutral"]),
        "manipulation_risk": random.choice(["Low", "Medium", "High"])
    }