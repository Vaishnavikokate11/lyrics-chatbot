from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import joblib

lyrics = [
    "I love you forever my heart is yours",
    "I am crying alone in the dark night",
    "Dance and smile feel the happiness",
    "Never give up stand strong and fight",
    "My life is empty without your love",
    "Tears fall pain inside my heart"
]

moods = [
    "Romantic",
    "Sad",
    "Happy",
    "Motivational",
    "Romantic",
    "Sad"
]

vectorizer = TfidfVectorizer(stop_words="english")
X = vectorizer.fit_transform(lyrics)

model = MultinomialNB()
model.fit(X, moods)

joblib.dump(model, "mood_model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("Mood model trained successfully ✅")
