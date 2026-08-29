import pandas as pd
import json
import re

# -----------------------------
# CLEANING FUNCTION
# -----------------------------
def clean_text(text):
    text = str(text).lower()

    # remove html
    text = re.sub(r"<.*?>", " ", text)

    # remove urls
    text = re.sub(r"http\S+|www\S+", " ", text)

    # remove special symbols
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)

    # remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


# -----------------------------
# LOAD CSV DATASET
# -----------------------------
csv_path = "dataset/phishing_dataset_with_category.csv"

csv_df = pd.read_csv(csv_path)

print("CSV Columns:")
print(csv_df.columns)

# Correct column names from your CSV
csv_text_column = "text"
csv_label_column = "label"

csv_df = csv_df[[csv_text_column, csv_label_column]]

csv_df.columns = ["text", "label"]

csv_df["text"] = csv_df["text"].apply(clean_text)


# -----------------------------
# LOAD JSONL DATASET
# -----------------------------
jsonl_path = "dataset/phishing and benign email dataset.jsonl"

json_rows = []

with open(jsonl_path, "r", encoding="utf-8") as file:
    for line in file:
        json_rows.append(json.loads(line))

json_df = pd.DataFrame(json_rows)

print("\nJSONL Columns:")
print(json_df.columns)

# IMPORTANT:
# We will inspect JSON columns automatically
# Change these later if needed
json_text_column = "body"
json_label_column = "label"

json_df = json_df[[json_text_column, json_label_column]]

json_df.columns = ["text", "label"]

json_df["text"] = json_df["text"].apply(clean_text)


# -----------------------------
# MERGE DATASETS
# -----------------------------
final_df = pd.concat([csv_df, json_df], ignore_index=True)

# remove empty rows
final_df = final_df.dropna()

# remove duplicates
final_df = final_df.drop_duplicates()

print("\nFinal Dataset Shape:")
print(final_df.shape)

print("\nLabel Counts:")
print(final_df["label"].value_counts())


# -----------------------------
# SAVE CLEAN DATASET
# -----------------------------
final_df.to_csv(
    "dataset/final_social_engineering_dataset.csv",
    index=False
)

print("\n✅ Final dataset saved successfully!")