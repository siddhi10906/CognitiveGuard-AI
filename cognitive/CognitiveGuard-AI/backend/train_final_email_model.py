import pandas as pd
import re
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "email" / "merged_email_dataset.csv"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(exist_ok=True)


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"http\S+|www\S+", " url ", text)
    text = re.sub(r"\S+@\S+", " email ", text)
    text = re.sub(r"\b\d{10,}\b", " phone ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


print("Loading dataset...")
df = pd.read_csv(DATASET_PATH)

df = df.fillna("")
df["subject"] = df["subject"].astype(str)
df["body"] = df["body"].astype(str)
df["label"] = df["label"].astype(str).str.lower().str.strip()

df = df[df["label"].isin(["safe", "phishing"])]

df["combined_text"] = (
    "subject: " + df["subject"] + " body: " + df["body"]
)

print("Cleaning text...")
df["clean_text"] = df["combined_text"].apply(clean_text)

X = df["clean_text"]
y = df["label"]

print("Splitting dataset...")
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Vectorizing text...")
vectorizer = TfidfVectorizer(
    max_features=50000,
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95,
    sublinear_tf=True
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print("Training model...")
model = LogisticRegression(
    max_iter=3000,
    class_weight="balanced",
    solver="liblinear"
)

model.fit(X_train_vec, y_train)

print("Testing model...")
y_pred = model.predict(X_test_vec)

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

joblib.dump(model, MODEL_DIR / "final_email_model.pkl")
joblib.dump(vectorizer, MODEL_DIR / "final_email_vectorizer.pkl")

print("\nDONE")
print("Saved:")
print("models/final_email_model.pkl")
print("models/final_email_vectorizer.pkl")