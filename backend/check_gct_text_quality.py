import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

GCT_PATH = os.path.join(
    BASE_DIR,
    "dataset",
    "sms_raw",
    "GCT_phase1_100k.csv"
)

df = pd.read_csv(GCT_PATH)

print("\nNull text count:")
print(df["text_transcript"].isnull().sum())

print("\nEmpty text count:")
print((df["text_transcript"].astype(str).str.strip() == "").sum())

print("\nAverage text length:")
print(df["text_transcript"].astype(str).str.len().mean())

print("\nExample phishing rows:")
print(
    df[df["attack_type"] == "phishing"][
        ["text_transcript", "attack_type"]
    ].head(10)
)

print("\nExample social engineering rows:")
print(
    df[df["attack_type"] == "social_engineering"][
        ["text_transcript", "attack_type"]
    ].head(10)
)