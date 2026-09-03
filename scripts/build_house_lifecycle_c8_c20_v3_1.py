from pathlib import Path
import pandas as pd

ROOT = Path.home() / "Downloads" / "house_bills_c8_c20_project"
DERIVED = ROOT / "derived"
AUDITS = ROOT / "audits"

INPUT_FILE = (
    DERIVED
    / "canonical_house_bill_lifecycle_c8_c20_v3.csv"
)

OUTPUT_FILE = (
    DERIVED
    / "canonical_house_bill_lifecycle_c8_c20_v3_1.csv"
)

INVENTORY_FILE = (
    AUDITS
    / "canonical_house_bill_lifecycle_c8_c20_inventory_v3_1.csv"
)

DATE_ORDER_AUDIT_FILE = (
    AUDITS
    / "canonical_house_bill_lifecycle_c8_c20_date_order_issues_v3_1.csv"
)

FIELD_SEMANTICS_FILE = (
    AUDITS
    / "canonical_house_bill_lifecycle_c8_c20_chronology_field_notes_v3_1.csv"
)


def as_boolean(series):
    values = (
        series.astype("string")
        .str.strip()
        .str.lower()
    )

    return values.map(
        {
            "true": True,
            "false": False,
            "1": True,
            "0": False,
            "yes": True,
            "no": False,
        }
    ).astype(
        "boolean"
    )


print("Loading:")
print(INPUT_FILE)

df = pd.read_csv(
    INPUT_FILE,
    dtype={
        "canonical_bill_key": "string",
        "normalized_hb_bill_id": "string",
    },
    low_memory=False,
)

date_columns = [
    "date_filed_harmonized",
    "date_first_stage_harmonized",
    "date_house_urgent_harmonized",
    "date_house_second_read_harmonized",
    "date_house_third_read_harmonized",
    "date_house_to_senate_transmission_harmonized",
    "date_senate_receipt_harmonized",
    "date_enactment_harmonized",
]

for column in date_columns:
    if column in df.columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
        )

df["first_stage_before_filing"] = (
    df["date_first_stage_harmonized"].notna()
    & df["date_filed_harmonized"].notna()
    & (
        df["date_first_stage_harmonized"]
        < df["date_filed_harmonized"]
    )
)

df["second_read_before_first_stage"] = (
    df["date_house_second_read_harmonized"].notna()
    & df["date_first_stage_harmonized"].notna()
    & (
        df["date_house_second_read_harmonized"]
        < df["date_first_stage_harmonized"]
    )
)

df["third_read_before_second_read"] = (
    df["date_house_third_read_harmonized"].notna()
    & df["date_house_second_read_harmonized"].notna()
    & (
        df["date_house_third_read_harmonized"]
        < df["date_house_second_read_harmonized"]
    )
)

df["third_read_before_first_stage"] = (
    df["date_house_third_read_harmonized"].notna()
    & df["date_first_stage_harmonized"].notna()
    & (
        df["date_house_third_read_harmonized"]
        < df["date_first_stage_harmonized"]
    )
)

df["any_direct_date_order_violation"] = (
    df[
        [
            "first_stage_before_filing",
            "second_read_before_first_stage",
            "third_read_before_second_read",
            "third_read_before_first_stage",
        ]
    ]
    .any(axis=1)
)

df["timing_analysis_date_order_eligible"] = (
    ~df["any_direct_date_order_violation"]
)

if "chronology_requires_review" in df.columns:
    df["source_chronology_requires_review"] = as_boolean(
        df["chronology_requires_review"]
    )
else:
    df["source_chronology_requires_review"] = pd.Series(
        pd.NA,
        index=df.index,
        dtype="boolean",
    )

if "house_third_read_chronology_valid" in df.columns:
    df["source_third_read_chronology_valid"] = as_boolean(
        df["house_third_read_chronology_valid"]
    )
else:
    df["source_third_read_chronology_valid"] = pd.Series(
        pd.NA,
        index=df.index,
        dtype="boolean",
    )

df["house_chronology_issue_v3_original"] = as_boolean(
    df["house_chronology_issue"]
)

df["house_chronology_issue"] = (
    df["any_direct_date_order_violation"]
)

df["days_filed_to_first_stage"] = (
    df["date_first_stage_harmonized"]
    - df["date_filed_harmonized"]
).dt.days

df["days_first_to_second_read"] = (
    df["date_house_second_read_harmonized"]
    - df["date_first_stage_harmonized"]
).dt.days

df["days_second_to_third_read"] = (
    df["date_house_third_read_harmonized"]
    - df["date_house_second_read_harmonized"]
).dt.days

df["days_filed_to_third_read"] = (
    df["date_house_third_read_harmonized"]
    - df["date_filed_harmonized"]
).dt.days

duration_columns = [
    "days_filed_to_first_stage",
    "days_first_to_second_read",
    "days_second_to_third_read",
    "days_filed_to_third_read",
]

for column in duration_columns:
    invalid_column = (
        f"{column}_invalid"
    )

    df[invalid_column] = (
        df[column].notna()
        & df[column].lt(0)
    )

    df.loc[
        df[invalid_column],
        column,
    ] = pd.NA

issue_rows = df.loc[
    df["any_direct_date_order_violation"]
].copy()

issue_columns = [
    "canonical_bill_key",
    "congress",
    "normalized_hb_bill_id",
    "bill_number",
    "date_filed_harmonized",
    "date_first_stage_harmonized",
    "date_house_second_read_harmonized",
    "date_house_third_read_harmonized",
    "first_stage_before_filing",
    "second_read_before_first_stage",
    "third_read_before_second_read",
    "third_read_before_first_stage",
    "source_chronology_requires_review",
    "source_third_read_chronology_valid",
    "house_chronology_issue_v3_original",
    "source_period",
    "source_dataset",
]

issue_columns = [
    column
    for column in issue_columns
    if column in issue_rows.columns
]

issue_rows[
    issue_columns
].sort_values(
    [
        "congress",
        "bill_number",
    ]
).to_csv(
    DATE_ORDER_AUDIT_FILE,
    index=False,
    date_format="%Y-%m-%d",
)

inventory = (
    df.groupby(
        [
            "congress",
            "source_period",
            "source_dataset",
        ],
        dropna=False,
    )
    .agg(
        n_bills=(
            "canonical_bill_key",
            "size",
        ),
        n_first_stage=(
            "reached_house_first_stage",
            "sum",
        ),
        n_second_read=(
            "reached_house_second_read",
            "sum",
        ),
        n_third_read=(
            "reached_house_third_read",
            "sum",
        ),
        n_direct_date_order_violations=(
            "any_direct_date_order_violation",
            "sum",
        ),
        n_source_review_flags=(
            "source_chronology_requires_review",
            "sum",
        ),
        n_invalid_filed_to_first=(
            "days_filed_to_first_stage_invalid",
            "sum",
        ),
        n_invalid_first_to_second=(
            "days_first_to_second_read_invalid",
            "sum",
        ),
        n_invalid_second_to_third=(
            "days_second_to_third_read_invalid",
            "sum",
        ),
    )
    .reset_index()
)

inventory.to_csv(
    INVENTORY_FILE,
    index=False,
)

field_notes = pd.DataFrame(
    {
        "field": [
            "house_chronology_issue_v3_original",
            "source_chronology_requires_review",
            "source_third_read_chronology_valid",
            "first_stage_before_filing",
            "second_read_before_first_stage",
            "third_read_before_second_read",
            "third_read_before_first_stage",
            "any_direct_date_order_violation",
            "house_chronology_issue",
            "timing_analysis_date_order_eligible",
        ],
        "meaning": [
            "Original v3 composite field; do not use for timing exclusions because it conflated source metadata with direct date-order checks.",
            "Source-pipeline review flag; preserve as metadata and do not treat as a direct timestamp-order error.",
            "Source third-reading recovery/validation flag; preserve as metadata and do not treat as a direct timestamp-order error without source-specific interpretation.",
            "Direct timestamp check: first stage occurs before filing.",
            "Direct timestamp check: second reading occurs before first stage.",
            "Direct timestamp check: third reading occurs before second reading.",
            "Direct timestamp check: third reading occurs before first stage.",
            "True when any direct timestamp-order check is violated.",
            "Corrected v3.1 chronology indicator, equivalent to any_direct_date_order_violation.",
            "True when no direct timestamp-order violation is present.",
        ],
    }
)

field_notes.to_csv(
    FIELD_SEMANTICS_FILE,
    index=False,
)

df.to_csv(
    OUTPUT_FILE,
    index=False,
    date_format="%Y-%m-%d",
)

print("\nSUCCESS")
print("Rows:", len(df))
print(
    "Unique canonical keys:",
    df["canonical_bill_key"].nunique(),
)

print("\nDirect date-order violations:")
print(
    int(
        df[
            "any_direct_date_order_violation"
        ].sum()
    )
)

print("\nCongress inventory:")
print(
    inventory.to_string(
        index=False,
    )
)

print("\nFiles written:")
print(OUTPUT_FILE)
print(INVENTORY_FILE)
print(DATE_ORDER_AUDIT_FILE)
print(FIELD_SEMANTICS_FILE)
