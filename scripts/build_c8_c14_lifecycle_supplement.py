from pathlib import Path
import hashlib
import pandas as pd

ROOT = Path.home() / "Downloads" / "house_bills_c8_c20_project"
DERIVED = ROOT / "derived"
AUDITS = ROOT / "audits"

SOURCE_FILE = Path(
    "/Users/hollyjansen/Library/CloudStorage/"
    "OneDrive-UCSanDiego/HOR_Data/HOR_Merge/HOR_MERGE/"
    "author_bill_analysis_C8_14_third_read_fully_recovered_v1_2026-09-01.csv"
)

OUTPUT_FILE = (
    DERIVED
    / "c8_c14_validated_lifecycle_supplement_v1.csv"
)

AUDIT_FILE = (
    AUDITS
    / "c8_c14_validated_lifecycle_supplement_key_audit_v1.csv"
)

def sha256_file(path):
    hasher = hashlib.sha256()

    with open(
        path,
        "rb",
    ) as file:
        for block in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            hasher.update(block)

    return hasher.hexdigest()

columns = [
    "congress",
    "bill_id",
    "canonical_bill_key",
    "bill_number_key",
    "date_filed",
    "date_first_read_final",
    "first_read_date_source",
    "date_second_read_final",
    "second_read_date_recovery_source",
    "second_read_date_recovery_method",
    "second_read_date_recovery_confidence",
    "second_reading_exact_date_survival_eligible_final",
    "date_house_third_read_final",
    "date_house_third_read_final_source",
    "date_house_third_read_was_recovered",
    "third_read_recovery_method",
    "third_read_recovery_source",
    "house_third_read_chronology_valid",
    "eligible_house_third_read_timing_analysis",
    "date_house_to_senate_transmission_repaired",
    "date_senate_receipt",
    "date_enactment",
    "status_text_harmonized",
    "bill_outcome",
    "enacted",
    "enacted_harmonized",
    "house_third_read_observability",
    "house_third_read_expected",
    "house_third_read_observed",
    "house_third_read_unresolved_expected",
    "second_read_observability",
    "second_read_expected",
    "second_read_observed",
    "second_read_unresolved_expected",
    "house_third_read_recovery_status",
    "second_read_date_analysis_status",
    "house_third_read_date_analysis_status",
    "reading_stage_reconciled_flag",
    "reading_stage_reconciliation_note",
    "chronology_requires_review",
    "chronology_anomaly_diagnosis",
    "chronology_repair_applied",
    "chronology_repair_rule_identifier",
]

header = pd.read_csv(
    SOURCE_FILE,
    nrows=0,
)

available_columns = [
    column
    for column in columns
    if column in header.columns
]

missing_columns = [
    column
    for column in columns
    if column not in header.columns
]

if missing_columns:
    print("Warning: requested fields not found:")
    for column in missing_columns:
        print(column)

df = pd.read_csv(
    SOURCE_FILE,
    usecols=available_columns,
    dtype={
        "bill_id": "string",
        "canonical_bill_key": "string",
        "bill_number_key": "string",
    },
    low_memory=False,
)

df["congress"] = pd.to_numeric(
    df["congress"],
    errors="coerce",
).astype(
    "Int64"
)

df["canonical_bill_key"] = (
    df["canonical_bill_key"]
    .astype("string")
    .str.strip()
)

for column in [
    "date_filed",
    "date_first_read_final",
    "date_second_read_final",
    "date_house_third_read_final",
    "date_house_to_senate_transmission_repaired",
    "date_senate_receipt",
    "date_enactment",
]:
    if column in df.columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
        )

df["c8_c14_lifecycle_source_file"] = str(
    SOURCE_FILE
)

df["c8_c14_lifecycle_source_sha256"] = sha256_file(
    SOURCE_FILE
)

df["c8_c14_lifecycle_source_snapshot"] = (
    "2026-09-01"
)

df["c8_c14_lifecycle_source_type"] = (
    "validated_bill_level_lifecycle_recovery"
)

duplicate_keys = df.loc[
    df.duplicated(
        subset=[
            "canonical_bill_key",
        ],
        keep=False,
    )
].copy()

audit = pd.DataFrame(
    {
        "metric": [
            "source_rows",
            "unique_canonical_bill_keys",
            "duplicate_canonical_bill_keys",
            "missing_canonical_bill_keys",
            "min_congress",
            "max_congress",
        ],
        "value": [
            len(df),
            df["canonical_bill_key"].nunique(),
            len(duplicate_keys),
            int(
                df["canonical_bill_key"]
                .isna()
                .sum()
            ),
            df["congress"].min(),
            df["congress"].max(),
        ],
    }
)

audit.to_csv(
    AUDIT_FILE,
    index=False,
)

if not duplicate_keys.empty:
    duplicate_path = (
        AUDITS
        / "c8_c14_validated_lifecycle_supplement_duplicate_keys_v1.csv"
    )

    duplicate_keys.to_csv(
        duplicate_path,
        index=False,
        date_format="%Y-%m-%d",
    )

    raise ValueError(
        "Duplicate lifecycle keys found. "
        f"See: {duplicate_path}"
    )

df = df.sort_values(
    [
        "congress",
        "canonical_bill_key",
    ]
).reset_index(
    drop=True
)

df.to_csv(
    OUTPUT_FILE,
    index=False,
    date_format="%Y-%m-%d",
)

print("SUCCESS")
print("Rows:", len(df))
print(
    "Unique canonical bill keys:",
    df["canonical_bill_key"].nunique()
)
print("Output:")
print(OUTPUT_FILE)

print("\nKey audit:")
print(
    audit.to_string(
        index=False
    )
)
