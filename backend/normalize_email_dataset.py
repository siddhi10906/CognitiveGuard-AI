import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
EMAIL_FOLDER = BASE_DIR / "dataset" / "email"

all_dataframes = []


def normalize_label(value):
    value = str(value).lower().strip()

    phishing_keywords = [
        "1",
        "spam",
        "phishing",
        "fraud",
        "scam",
        "malicious"
    ]

    for word in phishing_keywords:
        if word == value or word in value:
            return "phishing"

    return "safe"


def process_dataframe(df):

    columns = [c.lower().strip() for c in df.columns]
    df.columns = columns

    subject_col = None
    body_col = None
    label_col = None

    # SUBJECT
    for col in columns:
        if col in ["subject", "title"]:
            subject_col = col
            break

    # BODY
    for col in columns:
        if col in [
            "body",
            "text",
            "content",
            "message",
            "email",
            "body_plain",
            "text_combined",
            "raw_text"
        ]:
            body_col = col
            break

    # LABEL
    for col in columns:
        if col in [
            "label",
            "class",
            "type",
            "spam",
            "category"
        ]:
            label_col = col
            break

    if body_col is None or label_col is None:
        return None

    # If no subject exists
    if subject_col is None:
        df["subject"] = ""
        subject_col = "subject"

    final_df = pd.DataFrame()

    final_df["subject"] = df[subject_col].astype(str)
    final_df["body"] = df[body_col].astype(str)

    final_df["label"] = (
        df[label_col]
        .apply(normalize_label)
    )

    return final_df


for file in EMAIL_FOLDER.glob("*.csv"):

    try:
        print(f"\nProcessing: {file.name}")

        df = pd.read_csv(file)

        normalized = process_dataframe(df)

        if normalized is not None:

            print(f"Added rows: {len(normalized)}")

            all_dataframes.append(normalized)

        else:
            print("Skipped")

    except Exception as e:
        print(f"Error: {e}")


merged_df = pd.concat(
    all_dataframes,
    ignore_index=True
)

print("\nBefore duplicates:", len(merged_df))

merged_df = merged_df.drop_duplicates()

print("After duplicates:", len(merged_df))

# Remove empty bodies
merged_df = merged_df[
    merged_df["body"].str.strip() != ""
]

# Shuffle dataset
merged_df = merged_df.sample(
    frac=1,
    random_state=42
)

OUTPUT_PATH = (
    EMAIL_FOLDER / "merged_email_dataset.csv"
)

merged_df.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nDONE")
print("Final dataset size:", len(merged_df))

print("\nLabel distribution:")
print(merged_df["label"].value_counts())

print("\nSaved to:")
print(OUTPUT_PATH)