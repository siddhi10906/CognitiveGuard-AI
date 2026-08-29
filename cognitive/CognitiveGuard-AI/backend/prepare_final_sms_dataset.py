import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INPUT_PATH = os.path.join(BASE_DIR, "dataset", "normalized_sms_dataset.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "dataset", "final_sms_dataset.csv")

df = pd.read_csv(INPUT_PATH)

print("\nOriginal normalized dataset:")
print(df["label"].value_counts())

benign_df = df[df["label"] == "benign"]
phishing_df = df[df["label"] == "phishing"]
spam_df = df[df["label"] == "spam"]

# Keep all phishing and spam because they are important threat classes
phishing_final = phishing_df
spam_final = spam_df

# Keep more benign, but not too much
benign_final = benign_df.sample(
    n=min(len(benign_df), 15000),
    random_state=42
)

final_df = pd.concat(
    [benign_final, phishing_final, spam_final],
    ignore_index=True
)

final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)

print("\nFinal SMS training dataset:")
print(final_df["label"].value_counts())
print("\nTotal Rows:", len(final_df))

final_df[["text", "label"]].to_csv(OUTPUT_PATH, index=False)

print(f"\nFinal SMS dataset saved at:\n{OUTPUT_PATH}")