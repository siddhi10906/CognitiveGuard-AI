import os
import re
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SMS_RAW_DIR = os.path.join(BASE_DIR, "dataset", "sms_raw")
OUTPUT_PATH = os.path.join(BASE_DIR, "dataset", "normalized_sms_dataset.csv")


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"http\S+|www\S+", " url ", text)
    text = re.sub(r"\S+@\S+", " email ", text)
    text = re.sub(r"\b\d{10,}\b", " phone ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def normalize_label(label):
    label = str(label).lower().strip()

    if label in ["ham", "benign", "safe", "legitimate", "legit", "normal", "0"]:
        return "benign"

    if label in ["spam", "1"]:
        return "spam"

    if label in ["smishing", "phishing", "phish", "malicious", "fraud", "scam"]:
        return "phishing"

    return None


def process_normal_dataset(df, file):
    text_candidates = ["text", "message", "sms", "content", "body", "v2"]
    label_candidates = ["label", "class", "category", "target", "type", "v1"]

    text_col = None
    label_col = None

    for col in df.columns:
        col_clean = col.lower().strip()

        if col_clean in text_candidates:
            text_col = col

        if col_clean in label_candidates:
            label_col = col

    if text_col is None or label_col is None:
        print("Skipped -> text/label columns not found")
        return None

    temp_df = df[[text_col, label_col]].copy()
    temp_df.columns = ["text", "label"]

    temp_df.dropna(subset=["text", "label"], inplace=True)

    temp_df["label"] = temp_df["label"].apply(normalize_label)
    temp_df.dropna(subset=["label"], inplace=True)

    temp_df["text"] = temp_df["text"].apply(clean_text)
    temp_df = temp_df[temp_df["text"].str.len() > 5]

    temp_df.drop_duplicates(subset=["text"], inplace=True)
    temp_df["source_file"] = file

    return temp_df


def process_gct_dataset(df, file):
    required_cols = ["text_transcript", "human_verified_label", "attack_type"]

    for col in required_cols:
        if col not in df.columns:
            print("Skipped GCT -> required columns missing")
            return None

    temp_df = df[["text_transcript", "human_verified_label", "attack_type"]].copy()
    temp_df.columns = ["text", "human_verified_label", "attack_type"]

    temp_df.dropna(subset=["text", "human_verified_label", "attack_type"], inplace=True)

    temp_df["attack_type"] = temp_df["attack_type"].astype(str).str.lower().str.strip()
    temp_df["human_verified_label"] = temp_df["human_verified_label"].astype(str).str.strip()

    # Use human_verified_label as main truth:
    # 0 = benign, 1 = threat
    def map_gct_label(row):
        verified = row["human_verified_label"]
        attack = row["attack_type"]

        if verified == "0" or attack == "legitimate":
            return "benign"

        if verified == "1":
            if attack == "otp_fraud":
                return "phishing"

            if attack == "phishing":
                return "phishing"

            if attack == "social_engineering":
                return "phishing"

        return None

    temp_df["label"] = temp_df.apply(map_gct_label, axis=1)
    temp_df.dropna(subset=["label"], inplace=True)

    temp_df["text"] = temp_df["text"].apply(clean_text)
    temp_df = temp_df[temp_df["text"].str.len() > 5]

    # Remove very casual or adult/noisy phrases that were wrongly marked as attack
    noisy_patterns = [
        "watching telugu",
        "wat abt u",
        "your pussy",
        "sorry i ll call later",
        "had food",
        "where s mummy",
        "dad went out",
        "business now",
        "happy returns",
        "dinner rite",
        "movie",
        "bored",
        "friend",
    ]

    pattern = "|".join(noisy_patterns)
    temp_df = temp_df[~temp_df["text"].str.contains(pattern, case=False, na=False)]

    temp_df.drop_duplicates(subset=["text"], inplace=True)
    temp_df["source_file"] = file

    return temp_df[["text", "label", "source_file"]]


all_data = []

print("\n===== NORMALIZING SMS DATASETS - FINAL PIPELINE =====\n")

for file in os.listdir(SMS_RAW_DIR):
    if "gct" in file.lower():
        print(f"Skipping noisy dataset: {file}")
        continue
    if not file.endswith(".csv"):
        continue

    file_path = os.path.join(SMS_RAW_DIR, file)

    print(f"\nProcessing: {file}")

    try:
        df = pd.read_csv(file_path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding="latin1")

    print("Columns Found:", df.columns.tolist())

    if "gct" in file.lower() or "text_transcript" in df.columns:
        temp_df = process_gct_dataset(df, file)
    else:
        temp_df = process_normal_dataset(df, file)

    if temp_df is None or temp_df.empty:
        print("No rows added from this file.")
        continue

    print(f"Rows Added: {len(temp_df)}")
    print(temp_df["label"].value_counts())

    all_data.append(temp_df)


if not all_data:
    print("\nNo valid datasets found.")
    exit()


final_df = pd.concat(all_data, ignore_index=True)

final_df.drop_duplicates(subset=["text"], inplace=True)

final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)

print("\n===== FINAL NORMALIZED DATASET =====")
print(final_df["label"].value_counts())
print("\nTotal Rows:", len(final_df))

final_df.to_csv(OUTPUT_PATH, index=False)

print(f"\nNormalized dataset saved at:\n{OUTPUT_PATH}")