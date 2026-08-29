import pandas as pd
import re
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "url" / "merged_url_dataset.csv"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(exist_ok=True)


def clean_url(url):
    url = str(url).lower()
    url = re.sub(r"https?://", " protocol ", url)
    url = re.sub(r"www\.", " www ", url)
    url = re.sub(r"\d+", " number ", url)
    url = re.sub(r"[^a-zA-Z0-9\s]", " ", url)
    url = re.sub(r"\s+", " ", url).strip()
    return url


print("Loading URL dataset...")
df = pd.read_csv(DATASET_PATH)

df = df.fillna("")
df["url"] = df["url"].astype(str)
df["label"] = df["label"].astype(str).str.lower().str.strip()

df = df[df["label"].isin(["safe", "phishing"])]

print("Cleaning URLs...")
df["clean_url"] = df["url"].apply(clean_url)

X = df["clean_url"]
y = df["label"]

print("Splitting dataset...")
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Vectorizing URLs...")
vectorizer = TfidfVectorizer(
    analyzer="char",
    ngram_range=(3, 5),
    max_features=80000,
    min_df=2,
    sublinear_tf=True
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print("Training URL model...")
model = LogisticRegression(
    max_iter=3000,
    class_weight="balanced",
    solver="saga",
    n_jobs=-1
)

model.fit(X_train_vec, y_train)

print("Testing URL model...")
y_pred = model.predict(X_test_vec)

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

joblib.dump(model, MODEL_DIR / "final_url_model.pkl")
joblib.dump(vectorizer, MODEL_DIR / "final_url_vectorizer.pkl")

print("\nDONE")
print("Saved:")
print("models/final_url_model.pkl")
print("models/final_url_vectorizer.pkl")