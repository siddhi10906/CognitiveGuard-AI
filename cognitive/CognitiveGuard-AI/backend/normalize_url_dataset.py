import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
URL_FOLDER = BASE_DIR / "dataset" / "url"

all_dataframes = []


def normalize_label(value):

    value = str(value).lower().strip()

    if any(word in value for word in [
        "phishing",
        "malicious",
        "malware",
        "defacement",
        "1",
        "bad"
    ]):
        return "phishing"

    return "safe"


def process_dataframe(df):

    columns = [c.lower().strip() for c in df.columns]
    df.columns = columns

    url_col = None
    label_col = None

    # Possible URL column names
    for col in columns:
        if col in [
            "url",
            "domain",
            "link",
            "website",
            "raw_url"
        ]:
            url_col = col
            break

    # Possible label column names
    for col in columns:
        if col in [
            "label",
            "class",
            "type",
            "status",
            "result"
        ]:
            label_col = col
            break

    if url_col is None:
        return None

    # If no label exists
    if label_col is None:
        df["label"] = "phishing"
        label_col = "label"

    final_df = pd.DataFrame()

    final_df["url"] = df[url_col].astype(str)

    final_df["label"] = (
        df[label_col]
        .apply(normalize_label)
    )

    return final_df


for file in URL_FOLDER.glob("*.csv"):

    try:

        print(f"\nProcessing: {file.name}")

        df = pd.read_csv(
            file,
            low_memory=False,
            on_bad_lines="skip"
        )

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

# Remove empty URLs
merged_df = merged_df[
    merged_df["url"].str.strip() != ""
]

# Shuffle
merged_df = merged_df.sample(
    frac=1,
    random_state=42
)

OUTPUT_PATH = (
    URL_FOLDER / "merged_url_dataset.csv"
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