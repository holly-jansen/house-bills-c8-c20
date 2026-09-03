from pathlib import Path
import hashlib
import pandas as pd

ROOT = Path.home() / "Downloads" / "house_bills_c8_c20_project"
INPUT = ROOT / "input"
DERIVED = ROOT / "derived"
AUDITS = ROOT / "audits"

DERIVED.mkdir(
    parents=True,
    exist_ok=True,
)

AUDITS.mkdir(
    parents=True,
    exist_ok=True,
)

C8_C14_FILE = INPUT / "canonical_house_bill.csv"
C15_C20_FILE = INPUT / "house_milestone_analysis_c15_c20_ph_bill.csv"

OUTPUT_FILE = (
    DERIVED
    / "canonical_house_bill_harmonized_c8_c20_v2.csv"
)

INVENTORY_FILE = (
    AUDITS
    / "canonical_house_bill_harmonized_c8_c20_inventory_v2.csv"
)

KEY_AUDIT_FILE = (
    AUDITS
    / "canonical_house_bill_harmonized_c8_c20_key_audit_v2.csv"
)

SCHEMA_FILE = (
    AUDITS
    / "canonical_house_bill_harmonized_c8_c20_schema_v2.csv"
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

def clean_text(series):
    return (
        series.astype("string")
        .str.strip()
        .replace(
            {
                "": pd.NA,
                "nan": pd.NA,
                "None": pd.NA,
                "<NA>": pd.NA,
            }
        )
    )

def parse_date(series):
    values = (
        series.astype("string")
        .str.strip()
        .replace(
            {
                "": pd.NA,
                "nan": pd.NA,
                "None": pd.NA,
                "<NA>": pd.NA,
            }
        )
    )

    parsed = pd.to_datetime(
        values,
        format="%Y-%m-%d",
        errors="coerce",
    )

    missing = parsed.isna() & values.notna()

    parsed.loc[missing] = pd.to_datetime(
        values.loc[missing],
        format="%m/%d/%Y",
        errors="coerce",
    )

    missing = parsed.isna() & values.notna()

    parsed.loc[missing] = pd.to_datetime(
        values.loc[missing],
        format="%m/%d/%Y %H:%M:%S",
        errors="coerce",
    )

    return parsed

print("Loading C8–C14 canonical House source:")
print(C8_C14_FILE)

c8_c14_raw = pd.read_csv(
    C8_C14_FILE,
    dtype={
        "normalized_HB_bill_id": "string",
    },
    low_memory=False,
)

print("Loading C15–C20 ph-bill House source:")
print(C15_C20_FILE)

c15_c20_raw = pd.read_csv(
    C15_C20_FILE,
    dtype={
        "canonical_bill_key": "string",
        "bill_no": "string",
    },
    low_memory=False,
)

c8_c14 = c8_c14_raw.copy()

c8_c14["congress"] = pd.to_numeric(
    c8_c14["congress"],
    errors="coerce",
).astype(
    "Int64"
)

c8_c14["normalized_hb_bill_id"] = clean_text(
    c8_c14["normalized_HB_bill_id"]
)

c8_c14["bill_number"] = (
    c8_c14["normalized_hb_bill_id"]
    .str.extract(
        r"(\d+)",
        expand=False,
    )
    .astype("Int64")
)

c8_c14["canonical_bill_key"] = (
    c8_c14["congress"]
    .astype("string")
    + "_HB_"
    + c8_c14["bill_number"]
    .astype("string")
    .str.zfill(5)
)

c8_c14["date_filed_harmonized"] = parse_date(
    c8_c14["filing_date_raw_canonical"]
)

c8_c14["date_first_stage_harmonized"] = parse_date(
    c8_c14["referral_date_raw_canonical"]
)

c8_c14["date_first_stage_definition"] = (
    "canonical_house_referral_appearance_date"
)

c8_c14["date_first_stage_raw_label"] = (
    "referral_date_raw_canonical"
)

c8_c14["title_harmonized"] = clean_text(
    c8_c14["title_canonical"]
)

c8_c14["author_harmonized"] = clean_text(
    c8_c14["author_raw_canonical"]
)

c8_c14["primary_committee_harmonized"] = clean_text(
    c8_c14["primary_committee_raw_all_values"]
)

c8_c14["secondary_committee_harmonized"] = clean_text(
    c8_c14["secondary_committee_raw_all_values"]
)

c8_c14["third_committee_harmonized"] = clean_text(
    c8_c14["third_committee_raw_all_values"]
)

c8_c14["status_text_harmonized"] = clean_text(
    c8_c14["status_remarks_raw_all_values"]
)

c8_c14["republic_act_no_harmonized"] = clean_text(
    c8_c14["republic_act_no_raw_all_values"]
)

c8_c14["related_bill_no_harmonized"] = clean_text(
    c8_c14["related_bill_no_raw_all_values"]
)

c8_c14["senate_bill_no_harmonized"] = clean_text(
    c8_c14["senate_bill_no_raw_all_values"]
)

c8_c14["date_house_urgent_harmonized"] = pd.NaT
c8_c14["date_house_second_read_harmonized"] = pd.NaT
c8_c14["date_house_third_read_harmonized"] = pd.NaT
c8_c14["date_ra_harmonized"] = pd.NaT

c8_c14["committee_report_no_harmonized"] = pd.NA
c8_c14["submitting_committees_harmonized"] = pd.NA
c8_c14["committee_actions_harmonized"] = pd.NA
c8_c14["mother_bill_status_harmonized"] = pd.NA
c8_c14["substituted_by_harmonized"] = pd.NA
c8_c14["significance_harmonized"] = pd.NA

c8_c14["reached_house_first_stage"] = (
    c8_c14["date_first_stage_harmonized"]
    .notna()
)

c8_c14["reached_house_second_read"] = pd.NA
c8_c14["reached_house_third_read"] = pd.NA

c8_c14["first_stage_chronology_issue"] = (
    c8_c14["date_first_stage_harmonized"].notna()
    & c8_c14["date_filed_harmonized"].notna()
    & (
        c8_c14["date_first_stage_harmonized"]
        < c8_c14["date_filed_harmonized"]
    )
)

c8_c14["house_chronology_issue"] = (
    c8_c14["first_stage_chronology_issue"]
)

c8_c14["source_period"] = "C8_C14"
c8_c14["source_dataset"] = "canonical_house_bill"
c8_c14["source_file"] = str(
    C8_C14_FILE
)
c8_c14["source_file_sha256"] = sha256_file(
    C8_C14_FILE
)
c8_c14["source_repository"] = pd.NA
c8_c14["source_git_commit"] = pd.NA
c8_c14["source_type"] = (
    "canonicalized_historical_house_records"
)

c15_c20 = c15_c20_raw.copy()

c15_c20["congress"] = pd.to_numeric(
    c15_c20["congress"],
    errors="coerce",
).astype(
    "Int64"
)

c15_c20["normalized_hb_bill_id"] = clean_text(
    c15_c20["bill_no"]
)

c15_c20["bill_number"] = pd.to_numeric(
    c15_c20["bill_number"],
    errors="coerce",
).astype(
    "Int64"
)

c15_c20["canonical_bill_key"] = (
    c15_c20["congress"]
    .astype("string")
    + "_HB_"
    + c15_c20["bill_number"]
    .astype("string")
    .str.zfill(5)
)

c15_c20["date_filed_harmonized"] = parse_date(
    c15_c20["date_house_filed_ph_bill"]
)

c15_c20["date_first_stage_harmonized"] = parse_date(
    c15_c20["date_house_read_ph_bill"]
)

c15_c20["date_first_stage_definition"] = (
    "house_legis_date_read"
)

c15_c20["date_first_stage_raw_label"] = (
    "Date Read"
)

c15_c20["title_harmonized"] = pd.NA
c15_c20["author_harmonized"] = pd.NA

c15_c20["primary_committee_harmonized"] = clean_text(
    c15_c20["house_primary_referral_ph_bill"]
)

c15_c20["secondary_committee_harmonized"] = pd.NA
c15_c20["third_committee_harmonized"] = pd.NA

c15_c20["status_text_harmonized"] = clean_text(
    c15_c20["house_status_text_ph_bill"]
)

c15_c20["republic_act_no_harmonized"] = clean_text(
    c15_c20["ra_no_ph_bill"]
)

c15_c20["related_bill_no_harmonized"] = pd.NA

c15_c20["senate_bill_no_harmonized"] = clean_text(
    c15_c20["senate_bill_counterpart_ph_bill"]
)

c15_c20["date_house_urgent_harmonized"] = parse_date(
    c15_c20["date_house_urgent_ph_bill"]
)

c15_c20["date_house_second_read_harmonized"] = parse_date(
    c15_c20["date_house_second_read_ph_bill"]
)

c15_c20["date_house_third_read_harmonized"] = parse_date(
    c15_c20["date_house_third_read_ph_bill"]
)

c15_c20["date_ra_harmonized"] = parse_date(
    c15_c20["date_ra_ph_bill"]
)

c15_c20["committee_report_no_harmonized"] = clean_text(
    c15_c20["house_committee_report_no_ph_bill"]
)

c15_c20["submitting_committees_harmonized"] = clean_text(
    c15_c20["house_submitting_committees_ph_bill"]
)

c15_c20["committee_actions_harmonized"] = clean_text(
    c15_c20["house_committee_actions_raw_ph_bill"]
)

c15_c20["mother_bill_status_harmonized"] = clean_text(
    c15_c20["house_mother_bill_status_ph_bill"]
)

c15_c20["substituted_by_harmonized"] = clean_text(
    c15_c20["house_substituted_by_ph_bill"]
)

c15_c20["significance_harmonized"] = clean_text(
    c15_c20["significance"]
)

c15_c20["reached_house_first_stage"] = (
    c15_c20["date_first_stage_harmonized"]
    .notna()
)

c15_c20["reached_house_second_read"] = (
    c15_c20["date_house_second_read_harmonized"]
    .notna()
)

c15_c20["reached_house_third_read"] = (
    c15_c20["date_house_third_read_harmonized"]
    .notna()
)

c15_c20["first_stage_chronology_issue"] = (
    c15_c20["date_first_stage_harmonized"].notna()
    & c15_c20["date_filed_harmonized"].notna()
    & (
        c15_c20["date_first_stage_harmonized"]
        < c15_c20["date_filed_harmonized"]
    )
)

c15_c20["house_chronology_issue"] = (
    c15_c20["house_chronology_issue"]
    .fillna(False)
    | c15_c20["first_stage_chronology_issue"]
)

c15_c20["source_period"] = "C15_C20"
c15_c20["source_dataset"] = "ph_bill_house_milestone_analysis"
c15_c20["source_file"] = str(
    C15_C20_FILE
)
c15_c20["source_file_sha256"] = sha256_file(
    C15_C20_FILE
)
c15_c20["source_repository"] = clean_text(
    c15_c20["ph_bill_repository"]
)
c15_c20["source_git_commit"] = clean_text(
    c15_c20["ph_bill_git_commit"]
)
c15_c20["source_type"] = clean_text(
    c15_c20["ph_bill_source_type"]
)

common_columns = [
    "canonical_bill_key",
    "congress",
    "normalized_hb_bill_id",
    "bill_number",
    "date_filed_harmonized",
    "date_first_stage_harmonized",
    "date_first_stage_definition",
    "date_first_stage_raw_label",
    "date_house_urgent_harmonized",
    "date_house_second_read_harmonized",
    "date_house_third_read_harmonized",
    "date_ra_harmonized",
    "title_harmonized",
    "author_harmonized",
    "primary_committee_harmonized",
    "secondary_committee_harmonized",
    "third_committee_harmonized",
    "committee_report_no_harmonized",
    "submitting_committees_harmonized",
    "committee_actions_harmonized",
    "status_text_harmonized",
    "republic_act_no_harmonized",
    "related_bill_no_harmonized",
    "senate_bill_no_harmonized",
    "mother_bill_status_harmonized",
    "substituted_by_harmonized",
    "significance_harmonized",
    "reached_house_first_stage",
    "reached_house_second_read",
    "reached_house_third_read",
    "first_stage_chronology_issue",
    "house_chronology_issue",
    "source_period",
    "source_dataset",
    "source_file",
    "source_file_sha256",
    "source_repository",
    "source_git_commit",
    "source_type",
]

for column in common_columns:
    if column not in c8_c14.columns:
        c8_c14[column] = pd.NA

    if column not in c15_c20.columns:
        c15_c20[column] = pd.NA

combined = pd.concat(
    [
        c8_c14[common_columns],
        c15_c20[common_columns],
    ],
    ignore_index=True,
)

combined = combined.sort_values(
    [
        "congress",
        "bill_number",
    ],
    kind="stable",
).reset_index(
    drop=True
)

key_duplicates = combined.loc[
    combined.duplicated(
        subset=[
            "canonical_bill_key",
        ],
        keep=False,
    )
].sort_values(
    [
        "canonical_bill_key",
    ]
)

key_audit = pd.DataFrame(
    {
        "metric": [
            "c8_c14_rows",
            "c15_c20_rows",
            "combined_rows",
            "combined_unique_canonical_bill_keys",
            "combined_duplicate_canonical_bill_keys",
            "c8_c14_invalid_bill_numbers",
            "c15_c20_invalid_bill_numbers",
            "c8_c14_first_stage_before_filing",
            "c15_c20_first_stage_before_filing",
        ],
        "value": [
            len(c8_c14),
            len(c15_c20),
            len(combined),
            combined["canonical_bill_key"].nunique(),
            len(key_duplicates),
            int(c8_c14["bill_number"].isna().sum()),
            int(c15_c20["bill_number"].isna().sum()),
            int(c8_c14["first_stage_chronology_issue"].sum()),
            int(c15_c20["first_stage_chronology_issue"].sum()),
        ],
    }
)

key_audit.to_csv(
    KEY_AUDIT_FILE,
    index=False,
)

if not key_duplicates.empty:
    duplicate_file = (
        AUDITS
        / "canonical_house_bill_harmonized_c8_c20_duplicate_keys_v2.csv"
    )

    key_duplicates.to_csv(
        duplicate_file,
        index=False,
        date_format="%Y-%m-%d",
    )

    raise ValueError(
        "Duplicate canonical keys found. "
        f"See: {duplicate_file}"
    )

inventory = (
    combined.groupby(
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
        n_unique_bills=(
            "canonical_bill_key",
            "nunique",
        ),
        min_bill_number=(
            "bill_number",
            "min",
        ),
        max_bill_number=(
            "bill_number",
            "max",
        ),
        earliest_filing=(
            "date_filed_harmonized",
            "min",
        ),
        latest_filing=(
            "date_filed_harmonized",
            "max",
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
        n_chronology_issues=(
            "house_chronology_issue",
            "sum",
        ),
    )
    .reset_index()
)

inventory.to_csv(
    INVENTORY_FILE,
    index=False,
    date_format="%Y-%m-%d",
)

schema = pd.DataFrame(
    {
        "column": common_columns,
        "description": [
            "Stable cross-period House-bill identifier: Congress + HB number.",
            "Numbered Congress.",
            "Normalized House bill identifier, e.g. HB00065.",
            "Numeric component of the House bill identifier.",
            "Harmonized filing date; source-specific raw field retained in provenance documentation.",
            "First recorded House processing-stage date.",
            "Meaning of date_first_stage_harmonized for this source period.",
            "Original raw source field label supplying the first-stage date.",
            "House urgency date, available in C15–C20 source only.",
            "House second-reading approval date, available in C15–C20 source only.",
            "House third-reading approval date, available in C15–C20 source only.",
            "Republic Act date where available.",
            "Canonical/full House bill title where available.",
            "Canonical House bill author field where available.",
            "Primary House committee/referral field.",
            "Secondary House committee/referral field where available.",
            "Third House committee/referral field where available.",
            "Committee report number where available.",
            "Committees submitting the report where available.",
            "Source-preserved committee-action text where available.",
            "House status/remarks text.",
            "Republic Act number where available.",
            "Related House bill number where available.",
            "Senate bill counterpart where available.",
            "Mother-bill status where available.",
            "House substitute destination where available.",
            "National/local bill significance where available.",
            "Whether a first House processing-stage date is available.",
            "Whether a second-reading approval date is available.",
            "Whether a third-reading approval date is available.",
            "Whether first-stage date precedes filing date.",
            "Any retained/derived House chronology flag.",
            "Congress-range source layer.",
            "Source dataset label.",
            "Copied input file used for this record.",
            "SHA-256 checksum of copied input file.",
            "Source repository, when applicable.",
            "Source Git commit, when applicable.",
            "Description of source type/provenance.",
        ],
    }
)

schema.to_csv(
    SCHEMA_FILE,
    index=False,
)

combined.to_csv(
    OUTPUT_FILE,
    index=False,
    date_format="%Y-%m-%d",
)

print("\nSUCCESS")
print("Output:")
print(OUTPUT_FILE)

print("\nKey audit:")
print(
    key_audit.to_string(
        index=False,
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
print(KEY_AUDIT_FILE)
print(SCHEMA_FILE)
