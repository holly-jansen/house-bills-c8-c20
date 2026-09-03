from pathlib import Path
import pandas as pd

ROOT = Path.home() / "Downloads" / "house_bills_c8_c20_project"

CANONICAL_FILE = (
    ROOT
    / "input"
    / "canonical_house_bill.csv"
)

LIFECYCLE_FILE = Path(
    "/Users/hollyjansen/Library/CloudStorage/"
    "OneDrive-UCSanDiego/HOR_Data/HOR_Merge/HOR_MERGE/"
    "author_bill_analysis_C8_14_third_read_fully_recovered_v1_2026-09-01.csv"
)

AUDIT_FILE = (
    ROOT
    / "audits"
    / "c8_c14_canonical_missing_from_validated_lifecycle_v1.csv"
)

canonical = pd.read_csv(
    CANONICAL_FILE,
    dtype={
        "normalized_HB_bill_id": "string",
    },
    low_memory=False,
)

lifecycle = pd.read_csv(
    LIFECYCLE_FILE,
    dtype={
        "bill_id": "string",
        "canonical_bill_key": "string",
    },
    low_memory=False,
)

canonical["congress"] = pd.to_numeric(
    canonical["congress"],
    errors="coerce",
).astype(
    "Int64"
)

canonical["normalized_HB_bill_id"] = (
    canonical["normalized_HB_bill_id"]
    .astype("string")
    .str.strip()
)

canonical["canonical_bill_key"] = (
    canonical["congress"]
    .astype("string")
    + "_"
    + canonical["normalized_HB_bill_id"]
)

lifecycle["congress"] = pd.to_numeric(
    lifecycle["congress"],
    errors="coerce",
).astype(
    "Int64"
)

lifecycle["bill_id"] = (
    lifecycle["bill_id"]
    .astype("string")
    .str.strip()
)

lifecycle["canonical_bill_key_from_bill_id"] = (
    lifecycle["congress"]
    .astype("string")
    + "_"
    + lifecycle["bill_id"]
)

if "canonical_bill_key" in lifecycle.columns:
    lifecycle["canonical_bill_key"] = (
        lifecycle["canonical_bill_key"]
        .astype("string")
        .str.strip()
    )

key_comparison = lifecycle[
    [
        "congress",
        "bill_id",
        "canonical_bill_key_from_bill_id",
        "canonical_bill_key",
    ]
].copy()

key_comparison["key_matches"] = (
    key_comparison["canonical_bill_key_from_bill_id"]
    == key_comparison["canonical_bill_key"]
)

print("Lifecycle canonical-key agreement:")
print(
    key_comparison["key_matches"]
    .value_counts(
        dropna=False
    )
    .to_string()
)

lifecycle_keys = set(
    lifecycle[
        "canonical_bill_key_from_bill_id"
    ].dropna()
)

canonical["matched_in_validated_lifecycle"] = (
    canonical["canonical_bill_key"]
    .isin(
        lifecycle_keys
    )
)

missing = canonical.loc[
    ~canonical["matched_in_validated_lifecycle"]
].copy()

audit_columns = [
    "canonical_bill_key",
    "congress",
    "normalized_HB_bill_id",
    "filing_date_raw_canonical",
    "referral_date_raw_canonical",
    "title_canonical",
    "author_raw_canonical",
    "primary_committee_raw_all_values",
    "status_remarks_raw_all_values",
    "republic_act_no_raw_all_values",
    "identity_conflict_fields",
    "identity_conflict",
    "unresolved_case",
]

audit_columns = [
    column
    for column in audit_columns
    if column in missing.columns
]

missing[
    audit_columns
].sort_values(
    [
        "congress",
        "normalized_HB_bill_id",
    ]
).to_csv(
    AUDIT_FILE,
    index=False,
)

print("\nCanonical C8–C14 rows:", len(canonical))
print("Validated lifecycle rows:", len(lifecycle))
print(
    "Canonical bills matched to lifecycle:",
    int(
        canonical[
            "matched_in_validated_lifecycle"
        ].sum()
    )
)
print(
    "Canonical bills missing from lifecycle:",
    len(missing)
)

print("\nMissing bills by Congress:")
print(
    missing.groupby("congress")
    .size()
    .rename("n_missing")
    .to_string()
)

print("\nAudit output:")
print(AUDIT_FILE)
