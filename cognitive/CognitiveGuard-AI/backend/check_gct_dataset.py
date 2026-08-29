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

print("\nTotal rows:", len(df))

print("\nColumns:")
print(df.columns.tolist())

print("\nHuman Verified Label Counts:")
print(df["human_verified_label"].value_counts(dropna=False))

print("\nAttack Type Counts:")
print(df["attack_type"].value_counts(dropna=False))

print("\nSocial Engineering Pattern Counts:")
print(df["social_engineering_pattern"].value_counts(dropna=False))

print("\nSample Rows:")
print(df[[
    "text_transcript",
    "human_verified_label",
    "attack_type",
    "social_engineering_pattern"
]].head(20))