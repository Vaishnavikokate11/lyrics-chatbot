import joblib

model = joblib.load("mood_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

def predict_mood(lyrics):
    text = vectorizer.transform([lyrics])
    return model.predict(text)[0]
