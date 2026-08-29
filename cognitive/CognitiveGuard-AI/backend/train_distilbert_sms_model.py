import os
import numpy as np
import pandas as pd
import torch

from datasets import Dataset
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(BASE_DIR, "dataset", "final_sms_dataset.csv")
MODEL_SAVE_DIR = os.path.join(BASE_DIR, "models", "distilbert_sms_model")
REPORT_DIR = os.path.join(BASE_DIR, "reports")
REPORT_PATH = os.path.join(REPORT_DIR, "distilbert_sms_report.txt")

os.makedirs(MODEL_SAVE_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)


def main():
    print("Loading dataset...")

    df = pd.read_csv(DATASET_PATH)
    df = df.dropna(subset=["text", "label"])

    print("\nDataset distribution:")
    print(df["label"].value_counts())

    label_encoder = LabelEncoder()
    df["label_id"] = label_encoder.fit_transform(df["label"])

    print("\nLabel mapping:")
    for label, value in zip(label_encoder.classes_, label_encoder.transform(label_encoder.classes_)):
        print(f"{label} => {value}")

    train_df, test_df = train_test_split(
        df,
        test_size=0.2,
        random_state=42,
        stratify=df["label_id"]
    )

    tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")

    train_dataset = Dataset.from_pandas(train_df[["text", "label_id"]])
    test_dataset = Dataset.from_pandas(test_df[["text", "label_id"]])

    def tokenize(batch):
        return tokenizer(
            batch["text"],
            padding="max_length",
            truncation=True,
            max_length=128
        )

    train_dataset = train_dataset.map(tokenize, batched=True)
    test_dataset = test_dataset.map(tokenize, batched=True)

    train_dataset = train_dataset.rename_column("label_id", "labels")
    test_dataset = test_dataset.rename_column("label_id", "labels")

    train_dataset.set_format("torch", columns=["input_ids", "attention_mask", "labels"])
    test_dataset.set_format("torch", columns=["input_ids", "attention_mask", "labels"])

    model = DistilBertForSequenceClassification.from_pretrained(
        "distilbert-base-uncased",
        num_labels=len(label_encoder.classes_)
    )

    training_args = TrainingArguments(
        output_dir=os.path.join(BASE_DIR, "distilbert_training_output"),
        eval_strategy="epoch",
        save_strategy="epoch",
        learning_rate=2e-5,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        num_train_epochs=2,
        weight_decay=0.01,
        logging_dir=os.path.join(BASE_DIR, "logs"),
        logging_steps=100,
        save_total_limit=1,
        load_best_model_at_end=True
    )

    def compute_metrics(eval_pred):
        logits, labels = eval_pred
        predictions = np.argmax(logits, axis=1)

        return {
            "accuracy": accuracy_score(labels, predictions)
        }

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
        compute_metrics=compute_metrics
    )

    print("\nTraining DistilBERT SMS model...")
    trainer.train()

    print("\nEvaluating model...")
    predictions_output = trainer.predict(test_dataset)

    y_pred = np.argmax(predictions_output.predictions, axis=1)
    y_true = predictions_output.label_ids

    accuracy = accuracy_score(y_true, y_pred)

    report = classification_report(
        y_true,
        y_pred,
        target_names=label_encoder.classes_
    )

    matrix = confusion_matrix(y_true, y_pred)

    print("\nAccuracy:", accuracy)
    print("\nClassification Report:")
    print(report)
    print("\nConfusion Matrix:")
    print(matrix)

    print("\nSaving DistilBERT model...")

    model.save_pretrained(MODEL_SAVE_DIR)
    tokenizer.save_pretrained(MODEL_SAVE_DIR)

    np.save(os.path.join(MODEL_SAVE_DIR, "label_classes.npy"), label_encoder.classes_)

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("COGNITIVEGUARD AI - DISTILBERT SMS MODEL REPORT\n")
        f.write("=" * 60 + "\n\n")

        f.write("Dataset Used:\n")
        f.write("dataset/final_sms_dataset.csv\n\n")

        f.write("Dataset Distribution:\n")
        f.write(str(df["label"].value_counts()))
        f.write("\n\n")

        f.write("Label Mapping:\n")
        for label, value in zip(label_encoder.classes_, label_encoder.transform(label_encoder.classes_)):
            f.write(f"{label} => {value}\n")

        f.write("\nModel Used:\n")
        f.write("DistilBERT Transformer\n\n")

        f.write("Accuracy:\n")
        f.write(str(accuracy))
        f.write("\n\n")

        f.write("Classification Report:\n")
        f.write(report)
        f.write("\n")

        f.write("Confusion Matrix:\n")
        f.write(str(matrix))

    print("\nDistilBERT SMS model saved successfully.")
    print("Saved at:")
    print(MODEL_SAVE_DIR)

    print("\nReport saved at:")
    print(REPORT_PATH)


if __name__ == "__main__":
    main()