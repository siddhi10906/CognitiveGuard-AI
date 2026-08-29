import os
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(BASE_DIR, "dataset", "final_sms_dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")
REPORT_DIR = os.path.join(BASE_DIR, "reports")

MODEL_PATH = os.path.join(MODEL_DIR, "final_sms_model.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "final_sms_vectorizer.pkl")
ENCODER_PATH = os.path.join(MODEL_DIR, "final_sms_label_encoder.pkl")
REPORT_PATH = os.path.join(REPORT_DIR, "final_sms_model_report.txt")
CONFUSION_MATRIX_PATH = os.path.join(REPORT_DIR, "final_sms_confusion_matrix.png")
METRICS_CSV_PATH = os.path.join(REPORT_DIR, "final_sms_metrics.csv")

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)


def main():
    df = pd.read_csv(DATASET_PATH)

    print("\nFinal SMS Dataset Loaded")
    print(df["label"].value_counts())

    X = df["text"]
    y = df["label"]

    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    label_mapping = dict(
        zip(label_encoder.classes_, label_encoder.transform(label_encoder.classes_))
    )

    print("\nLabel Mapping:")
    for label, value in label_mapping.items():
        print(f"{label} => {value}")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y_encoded,
        test_size=0.2,
        random_state=42,
        stratify=y_encoded
    )

    vectorizer = TfidfVectorizer(
        max_features=40000,
        ngram_range=(1, 3),
        min_df=2,
        max_df=0.95,
        sublinear_tf=True
    )

    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    model = XGBClassifier(
        n_estimators=500,
        max_depth=6,
        learning_rate=0.08,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="multi:softprob",
        eval_metric="mlogloss",
        random_state=42,
        n_jobs=-1
    )

    print("\nTraining final SMS XGBoost model...")
    model.fit(X_train_vec, y_train)

    y_pred = model.predict(X_test_vec)

    accuracy = accuracy_score(y_test, y_pred)

    report = classification_report(
    y_test,
    y_pred,
    target_names=label_encoder.classes_
)

    report_dict = classification_report(
      y_test, 
      y_pred,
      target_names=label_encoder.classes_,
      output_dict=True )
    

    metrics_df = pd.DataFrame(report_dict).transpose()
    metrics_df.to_csv(METRICS_CSV_PATH)

    matrix = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(8, 6))
    sns.heatmap(
      matrix,
      annot=True,
      fmt="d",
      cmap="Blues",
      xticklabels=label_encoder.classes_,
      yticklabels=label_encoder.classes_)

    plt.title("CognitiveGuard AI - Final SMS Model Confusion Matrix")
    plt.xlabel("Predicted Label")
    plt.ylabel("Actual Label")
    plt.tight_layout()
    plt.savefig(CONFUSION_MATRIX_PATH, dpi=300)
    plt.close()

    print("\nAccuracy:", accuracy)

    print("\nClassification Report:")
    print(report)

    print("\nConfusion Matrix:")
    print(matrix)

    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(label_encoder, ENCODER_PATH)

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("COGNITIVEGUARD AI - FINAL SMS MODEL REPORT\n")
        f.write("=" * 55 + "\n\n")

        f.write("Dataset Used:\n")
        f.write("dataset/final_sms_dataset.csv\n\n")

        f.write("Class Distribution:\n")
        f.write(str(df["label"].value_counts()))
        f.write("\n\n")

        f.write("Label Mapping:\n")
        for label, value in label_mapping.items():
            f.write(f"{label} => {value}\n")

        f.write("\nModel Used:\n")
        f.write("TF-IDF Vectorizer + XGBoost Classifier\n\n")

        f.write("Accuracy:\n")
        f.write(str(accuracy))
        f.write("\n\n")

        f.write("Classification Report:\n")
        f.write(report)
        f.write("\n")

        f.write("Confusion Matrix:\n")
        f.write(str(matrix))
        f.write("\n\n")

        f.write("Saved Files:\n")
        f.write("models/final_sms_model.pkl\n")
        f.write("models/final_sms_vectorizer.pkl\n")
        f.write("models/final_sms_label_encoder.pkl\n")

    print("\nFinal SMS model saved successfully.")
    print("Saved files:")
    print("models/final_sms_model.pkl")
    print("models/final_sms_vectorizer.pkl")
    print("models/final_sms_label_encoder.pkl")

    print("\nReport saved at:")
    print("reports/final_sms_model_report.txt")


if __name__ == "__main__":
    main()