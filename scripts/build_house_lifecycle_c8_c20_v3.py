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

C8_C14_BASE_FILE = (
    INPUT
    / "canonical_house_bill.csv"
)

C8_C14_LIFECYCLE_FILE = (
    DERIVED
    / "c8_c14_validated_lifecycle_supplement_v1.csv"
)

C15_C20_FILE = (
    INPUT
    / "house_milestone_analysis_c15_c20_ph_bill.csv"
)

OUTPUT_FILE = (
    DERIVED
    / "canonical_house_bill_lifecycle_c8_c20_v3.csv"
)

KEY_AUDIT_FILE = (
    AUDITS
    / "canonical_house_bill_lifecycle_c8_c20_key_audit_v3.csv"
)

INVENTORY_FILE = (
    AUDITS
    / "canonical_house_bill_lifecycle_c8_c20_inventory_v3.csv"
)

UNMATCHED_C8_C14_FILE = (
    AUDITS
    / "c8_c14_unmatched_validated_lifecycle_records_v3.csv"
)

SCHEMA_FILE = (
    AUDITS
    / "canonical_house_bill_lifecycle_c8_c20_schema_v3.csv"
)

DUPLICATE_FILE = (
    AUDITS
    / "canonical_house_bill_lifecycle_c8_c20_duplicate_keys_v3.csv"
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


def parse_mixed_date(series):
    values = clean_text(series)

    parsed = pd.to_datetime(
        values,
        format="%Y-%m-%d",
        errors="coerce",
    )

    missing = (
        parsed.isna()
        & values.notna()
    )

    parsed.loc[missing] = pd.to_datetime(
        values.loc[missing],
        format="%m/%d/%Y",
        errors="coerce",
    )

    missing = (
        parsed.isna()
        & values.notna()
    )

    parsed.loc[missing] = pd.to_datetime(
        values.loc[missing],
        format="%m/%d/%Y %H:%M:%S",
        errors="coerce",
    )

    return parsed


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


def safe_column(df, column, default=pd.NA):
    if column in df.columns:
        return df[column]

    return pd.Series(
        default,
        index=df.index,
    )


def make_canonical_bill_key(congress, bill_number):
    return (
        congress.astype("Int64")
        .astype("string")
        + "_HB"
        + bill_number.astype("Int64")
        .astype("string")
        .str.zfill(5)
    )


print("Loading C8–C14 canonical House-bill universe:")
print(C8_C14_BASE_FILE)

c8_base = pd.read_csv(
    C8_C14_BASE_FILE,
    dtype={
        "normalized_HB_bill_id": "string",
    },
    low_memory=False,
)

print("Loading C8–C14 validated lifecycle supplement:")
print(C8_C14_LIFECYCLE_FILE)

c8_lifecycle = pd.read_csv(
    C8_C14_LIFECYCLE_FILE,
    dtype={
        "canonical_bill_key": "string",
        "bill_id": "string",
    },
    low_memory=False,
)

print("Loading C15–C20 House LEGIS milestone layer:")
print(C15_C20_FILE)

c15 = pd.read_csv(
    C15_C20_FILE,
    dtype={
        "canonical_bill_key": "string",
        "bill_no": "string",
    },
    low_memory=False,
)


# ---------------------------------------------------------------------
# C8–C14: full canonical universe and validated lifecycle supplement
# ---------------------------------------------------------------------

c8_base["congress"] = pd.to_numeric(
    c8_base["congress"],
    errors="coerce",
).astype(
    "Int64"
)

c8_base["normalized_hb_bill_id"] = clean_text(
    c8_base["normalized_HB_bill_id"]
)

c8_base["bill_number"] = (
    c8_base["normalized_hb_bill_id"]
    .str.extract(
        r"(\d+)",
        expand=False,
    )
    .astype("Int64")
)

c8_base["canonical_bill_key"] = make_canonical_bill_key(
    c8_base["congress"],
    c8_base["bill_number"],
)

if c8_base["canonical_bill_key"].isna().any():
    raise ValueError(
        "C8–C14 canonical base has missing standardized bill keys."
    )

if c8_base.duplicated(
    subset=["canonical_bill_key"]
).any():
    raise ValueError(
        "C8–C14 canonical base has duplicate standardized bill keys."
    )

c8_lifecycle["congress"] = pd.to_numeric(
    c8_lifecycle["congress"],
    errors="coerce",
).astype(
    "Int64"
)

c8_lifecycle["canonical_bill_key"] = clean_text(
    c8_lifecycle["canonical_bill_key"]
)

if c8_lifecycle["canonical_bill_key"].isna().any():
    raise ValueError(
        "C8–C14 lifecycle supplement has missing canonical bill keys."
    )

if c8_lifecycle.duplicated(
    subset=["canonical_bill_key"]
).any():
    raise ValueError(
        "C8–C14 lifecycle supplement has duplicate canonical bill keys."
    )

c8 = c8_base.merge(
    c8_lifecycle,
    on="canonical_bill_key",
    how="left",
    validate="one_to_one",
    suffixes=(
        "_base",
        "_lifecycle",
    ),
)

c8["c8_c14_lifecycle_matched"] = (
    safe_column(
        c8,
        "bill_id",
    ).notna()
)

c8["congress"] = pd.to_numeric(
    safe_column(
        c8,
        "congress_base",
    ).fillna(
        safe_column(
            c8,
            "congress_lifecycle",
        )
    ),
    errors="coerce",
).astype(
    "Int64"
)

c8["normalized_hb_bill_id"] = clean_text(
    c8["normalized_hb_bill_id"]
)

c8["bill_number"] = pd.to_numeric(
    c8["bill_number"],
    errors="coerce",
).astype(
    "Int64"
)

c8["date_filed_harmonized"] = parse_mixed_date(
    safe_column(
        c8,
        "date_filed",
    ).fillna(
        safe_column(
            c8,
            "filing_date_raw_canonical",
        )
    )
)

c8["date_first_stage_harmonized"] = parse_mixed_date(
    safe_column(
        c8,
        "date_first_read_final",
    ).fillna(
        safe_column(
            c8,
            "referral_date_raw_canonical",
        )
    )
)

c8["date_first_stage_definition"] = pd.Series(
    pd.NA,
    index=c8.index,
    dtype="string",
)

c8.loc[
    safe_column(
        c8,
        "date_first_read_final",
    ).notna(),
    "date_first_stage_definition",
] = "validated_house_first_reading_date"

c8.loc[
    safe_column(
        c8,
        "date_first_read_final",
    ).isna()
    & safe_column(
        c8,
        "referral_date_raw_canonical",
    ).notna(),
    "date_first_stage_definition",
] = "canonical_historical_referral_appearance_date"

c8["date_first_stage_source"] = clean_text(
    safe_column(
        c8,
        "first_read_date_source",
    )
)

c8["date_house_urgent_harmonized"] = pd.NaT

c8["date_house_second_read_harmonized"] = parse_mixed_date(
    safe_column(
        c8,
        "date_second_read_final",
    )
)

c8["date_house_third_read_harmonized"] = parse_mixed_date(
    safe_column(
        c8,
        "date_house_third_read_final",
    )
)

c8["date_house_to_senate_transmission_harmonized"] = (
    parse_mixed_date(
        safe_column(
            c8,
            "date_house_to_senate_transmission_repaired",
        )
    )
)

c8["date_senate_receipt_harmonized"] = parse_mixed_date(
    safe_column(
        c8,
        "date_senate_receipt",
    )
)

c8["date_enactment_harmonized"] = parse_mixed_date(
    safe_column(
        c8,
        "date_enactment",
    )
)

c8["title_harmonized"] = clean_text(
    safe_column(
        c8,
        "title_canonical",
    )
)

c8["author_harmonized"] = clean_text(
    safe_column(
        c8,
        "author_raw_canonical",
    )
)

c8["primary_committee_harmonized"] = clean_text(
    safe_column(
        c8,
        "primary_committee_raw_all_values",
    )
)

c8["secondary_committee_harmonized"] = clean_text(
    safe_column(
        c8,
        "secondary_committee_raw_all_values",
    )
)

c8["third_committee_harmonized"] = clean_text(
    safe_column(
        c8,
        "third_committee_raw_all_values",
    )
)

c8["committee_report_no_harmonized"] = pd.NA
c8["submitting_committees_harmonized"] = pd.NA
c8["committee_actions_harmonized"] = pd.NA
c8["mother_bill_status_harmonized"] = pd.NA
c8["substituted_by_harmonized"] = pd.NA
c8["significance_harmonized"] = pd.NA

c8["status_text_harmonized_final"] = clean_text(
    safe_column(
        c8,
        "status_text_harmonized",
    ).fillna(
        safe_column(
            c8,
            "status_remarks_raw_all_values",
        )
    )
)

c8["republic_act_no_harmonized"] = clean_text(
    safe_column(
        c8,
        "republic_act_no_raw_all_values",
    )
)

c8["related_bill_no_harmonized"] = clean_text(
    safe_column(
        c8,
        "related_bill_no_raw_all_values",
    )
)

c8["senate_bill_no_harmonized"] = clean_text(
    safe_column(
        c8,
        "senate_bill_no_raw_all_values",
    )
)

c8["reached_house_first_stage"] = (
    c8["date_first_stage_harmonized"].notna()
)

c8["reached_house_second_read"] = (
    c8["date_house_second_read_harmonized"].notna()
)

c8["reached_house_third_read"] = (
    c8["date_house_third_read_harmonized"].notna()
)

c8["first_stage_chronology_issue"] = (
    c8["date_first_stage_harmonized"].notna()
    & c8["date_filed_harmonized"].notna()
    & (
        c8["date_first_stage_harmonized"]
        < c8["date_filed_harmonized"]
    )
)

c8["second_to_third_duration_eligible"] = (
    c8["date_house_second_read_harmonized"].notna()
    & c8["date_house_third_read_harmonized"].notna()
    & (
        c8["date_house_third_read_harmonized"]
        >= c8["date_house_second_read_harmonized"]
    )
)

if "house_third_read_chronology_valid" in c8.columns:
    c8["house_third_read_chronology_valid"] = as_boolean(
        c8["house_third_read_chronology_valid"]
    )
else:
    c8["house_third_read_chronology_valid"] = (
        c8["date_house_third_read_harmonized"].isna()
        | c8["date_house_second_read_harmonized"].isna()
        | (
            c8["date_house_third_read_harmonized"]
            >= c8["date_house_second_read_harmonized"]
        )
    )

if "chronology_requires_review" in c8.columns:
    c8["chronology_requires_review"] = as_boolean(
        c8["chronology_requires_review"]
    )
else:
    c8["chronology_requires_review"] = pd.Series(
        False,
        index=c8.index,
        dtype="boolean",
    )

c8["house_chronology_issue"] = (
    c8["first_stage_chronology_issue"]
    | c8["chronology_requires_review"].fillna(False)
    | (
        c8["house_third_read_chronology_valid"]
        .eq(False)
        .fillna(False)
    )
)

c8["became_law_harmonized"] = as_boolean(
    safe_column(
        c8,
        "enacted_harmonized",
    ).fillna(
        safe_column(
            c8,
            "enacted",
        )
    )
)

c8["outcome_harmonized"] = clean_text(
    safe_column(
        c8,
        "bill_outcome",
    )
)

c8["first_read_source_detail"] = clean_text(
    safe_column(
        c8,
        "first_read_date_source",
    )
)

c8["second_read_source_detail"] = clean_text(
    safe_column(
        c8,
        "second_read_date_recovery_source",
    )
)

c8["third_read_source_detail"] = clean_text(
    safe_column(
        c8,
        "date_house_third_read_final_source",
    )
)

c8["third_read_recovery_method"] = clean_text(
    safe_column(
        c8,
        "third_read_recovery_method",
    )
)

c8["third_read_recovery_source"] = clean_text(
    safe_column(
        c8,
        "third_read_recovery_source",
    )
)

c8["third_read_observability"] = clean_text(
    safe_column(
        c8,
        "house_third_read_observability",
    )
)

c8["third_read_expected"] = as_boolean(
    safe_column(
        c8,
        "house_third_read_expected",
    )
)

c8["third_read_observed"] = as_boolean(
    safe_column(
        c8,
        "house_third_read_observed",
    )
)

c8["third_read_unresolved_expected"] = as_boolean(
    safe_column(
        c8,
        "house_third_read_unresolved_expected",
    )
)

c8["source_period"] = "C8_C14"
c8["source_dataset"] = (
    "canonical_house_bill_plus_validated_lifecycle"
)
c8["source_file_base"] = str(
    C8_C14_BASE_FILE
)
c8["source_file_lifecycle"] = str(
    C8_C14_LIFECYCLE_FILE
)
c8["source_file_base_sha256"] = sha256_file(
    C8_C14_BASE_FILE
)
c8["source_file_lifecycle_sha256"] = sha256_file(
    C8_C14_LIFECYCLE_FILE
)
c8["source_type"] = (
    "canonical_historical_house_records_"
    "plus_validated_lifecycle_recovery"
)
c8["source_repository"] = pd.NA
c8["source_git_commit"] = pd.NA


# ---------------------------------------------------------------------
# C15–C20: House LEGIS result-card milestone layer
# ---------------------------------------------------------------------

c15["congress"] = pd.to_numeric(
    c15["congress"],
    errors="coerce",
).astype(
    "Int64"
)

c15["normalized_hb_bill_id"] = clean_text(
    c15["bill_no"]
)

c15["bill_number"] = pd.to_numeric(
    c15["bill_number"],
    errors="coerce",
).astype(
    "Int64"
)

c15["canonical_bill_key"] = make_canonical_bill_key(
    c15["congress"],
    c15["bill_number"],
)

if c15["canonical_bill_key"].isna().any():
    raise ValueError(
        "C15–C20 House LEGIS source has missing standardized bill keys."
    )

if c15.duplicated(
    subset=["canonical_bill_key"]
).any():
    raise ValueError(
        "C15–C20 House LEGIS source has duplicate standardized bill keys."
    )

c15["date_filed_harmonized"] = parse_mixed_date(
    c15["date_house_filed_ph_bill"]
)

c15["date_first_stage_harmonized"] = parse_mixed_date(
    c15["date_house_read_ph_bill"]
)

c15["date_first_stage_definition"] = (
    "house_legis_date_read"
)

c15["date_first_stage_source"] = (
    "House LEGIS Date Read"
)

c15["date_house_urgent_harmonized"] = parse_mixed_date(
    c15["date_house_urgent_ph_bill"]
)

c15["date_house_second_read_harmonized"] = parse_mixed_date(
    c15["date_house_second_read_ph_bill"]
)

c15["date_house_third_read_harmonized"] = parse_mixed_date(
    c15["date_house_third_read_ph_bill"]
)

c15["date_house_to_senate_transmission_harmonized"] = pd.NaT
c15["date_senate_receipt_harmonized"] = pd.NaT

c15["date_enactment_harmonized"] = parse_mixed_date(
    c15["date_ra_ph_bill"]
)

c15["title_harmonized"] = pd.NA
c15["author_harmonized"] = pd.NA

c15["primary_committee_harmonized"] = clean_text(
    c15["house_primary_referral_ph_bill"]
)

c15["secondary_committee_harmonized"] = pd.NA
c15["third_committee_harmonized"] = pd.NA

c15["committee_report_no_harmonized"] = clean_text(
    c15["house_committee_report_no_ph_bill"]
)

c15["submitting_committees_harmonized"] = clean_text(
    c15["house_submitting_committees_ph_bill"]
)

c15["committee_actions_harmonized"] = clean_text(
    c15["house_committee_actions_raw_ph_bill"]
)

c15["mother_bill_status_harmonized"] = clean_text(
    c15["house_mother_bill_status_ph_bill"]
)

c15["substituted_by_harmonized"] = clean_text(
    c15["house_substituted_by_ph_bill"]
)

c15["significance_harmonized"] = clean_text(
    c15["significance"]
)

c15["status_text_harmonized_final"] = clean_text(
    c15["house_status_text_ph_bill"]
)

c15["republic_act_no_harmonized"] = clean_text(
    c15["ra_no_ph_bill"]
)

c15["related_bill_no_harmonized"] = pd.NA

c15["senate_bill_no_harmonized"] = clean_text(
    c15["senate_bill_counterpart_ph_bill"]
)

c15["reached_house_first_stage"] = (
    c15["date_first_stage_harmonized"].notna()
)

c15["reached_house_second_read"] = (
    c15["date_house_second_read_harmonized"].notna()
)

c15["reached_house_third_read"] = (
    c15["date_house_third_read_harmonized"].notna()
)

c15["first_stage_chronology_issue"] = (
    c15["date_first_stage_harmonized"].notna()
    & c15["date_filed_harmonized"].notna()
    & (
        c15["date_first_stage_harmonized"]
        < c15["date_filed_harmonized"]
    )
)

c15["second_to_third_duration_eligible"] = (
    c15["date_house_second_read_harmonized"].notna()
    & c15["date_house_third_read_harmonized"].notna()
    & (
        c15["date_house_third_read_harmonized"]
        >= c15["date_house_second_read_harmonized"]
    )
)

c15["house_third_read_chronology_valid"] = (
    c15["date_house_third_read_harmonized"].isna()
    | c15["date_house_second_read_harmonized"].isna()
    | (
        c15["date_house_third_read_harmonized"]
        >= c15["date_house_second_read_harmonized"]
    )
)

c15["chronology_requires_review"] = (
    safe_column(
        c15,
        "house_chronology_issue",
        False,
    )
    .fillna(False)
    .astype("boolean")
)

c15["house_chronology_issue"] = (
    safe_column(
        c15,
        "house_chronology_issue",
        False,
    )
    .fillna(False)
    .astype(bool)
    | c15["first_stage_chronology_issue"]
)

c15["became_law_harmonized"] = (
    clean_text(
        c15["ra_no_ph_bill"]
    )
    .notna()
)

c15["outcome_harmonized"] = pd.NA

c15["first_read_source_detail"] = (
    "House LEGIS Date Read"
)

c15["second_read_source_detail"] = (
    "House LEGIS Approved on Second Reading"
)

c15["third_read_source_detail"] = (
    "House LEGIS Approved on Third Reading"
)

c15["third_read_recovery_method"] = (
    "parsed_house_legis_result_card"
)

c15["third_read_recovery_source"] = (
    "House LEGIS"
)

c15["third_read_observability"] = pd.NA
c15["third_read_expected"] = pd.NA

c15["third_read_observed"] = (
    c15["date_house_third_read_harmonized"]
    .notna()
)

c15["third_read_unresolved_expected"] = pd.NA

c15["c8_c14_lifecycle_matched"] = pd.NA

c15["source_period"] = "C15_C20"
c15["source_dataset"] = (
    "ph_bill_house_milestone_analysis"
)
c15["source_file_base"] = str(
    C15_C20_FILE
)
c15["source_file_lifecycle"] = pd.NA
c15["source_file_base_sha256"] = sha256_file(
    C15_C20_FILE
)
c15["source_file_lifecycle_sha256"] = pd.NA
c15["source_type"] = clean_text(
    c15["ph_bill_source_type"]
)
c15["source_repository"] = clean_text(
    c15["ph_bill_repository"]
)
c15["source_git_commit"] = clean_text(
    c15["ph_bill_git_commit"]
)


# ---------------------------------------------------------------------
# Shared output schema and append
# ---------------------------------------------------------------------

common_columns = [
    "canonical_bill_key",
    "congress",
    "normalized_hb_bill_id",
    "bill_number",
    "date_filed_harmonized",
    "date_first_stage_harmonized",
    "date_first_stage_definition",
    "date_first_stage_source",
    "date_house_urgent_harmonized",
    "date_house_second_read_harmonized",
    "date_house_third_read_harmonized",
    "date_house_to_senate_transmission_harmonized",
    "date_senate_receipt_harmonized",
    "date_enactment_harmonized",
    "title_harmonized",
    "author_harmonized",
    "primary_committee_harmonized",
    "secondary_committee_harmonized",
    "third_committee_harmonized",
    "committee_report_no_harmonized",
    "submitting_committees_harmonized",
    "committee_actions_harmonized",
    "status_text_harmonized_final",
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
    "second_to_third_duration_eligible",
    "house_third_read_chronology_valid",
    "chronology_requires_review",
    "became_law_harmonized",
    "outcome_harmonized",
    "first_read_source_detail",
    "second_read_source_detail",
    "third_read_source_detail",
    "third_read_recovery_method",
    "third_read_recovery_source",
    "third_read_observability",
    "third_read_expected",
    "third_read_observed",
    "third_read_unresolved_expected",
    "c8_c14_lifecycle_matched",
    "source_period",
    "source_dataset",
    "source_file_base",
    "source_file_lifecycle",
    "source_file_base_sha256",
    "source_file_lifecycle_sha256",
    "source_type",
    "source_repository",
    "source_git_commit",
]

for column in common_columns:
    if column not in c8.columns:
        c8[column] = pd.NA

    if column not in c15.columns:
        c15[column] = pd.NA

combined = pd.concat(
    [
        c8[common_columns],
        c15[common_columns],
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
    drop=True,
)

duplicate_keys = combined.loc[
    combined.duplicated(
        subset=["canonical_bill_key"],
        keep=False,
    )
].copy()

if not duplicate_keys.empty:
    duplicate_keys.to_csv(
        DUPLICATE_FILE,
        index=False,
        date_format="%Y-%m-%d",
    )

    raise ValueError(
        "Duplicate standardized canonical keys found. "
        f"See: {DUPLICATE_FILE}"
    )

if combined["canonical_bill_key"].isna().any():
    raise ValueError(
        "Combined output has missing canonical bill keys."
    )


# ---------------------------------------------------------------------
# Audit outputs
# ---------------------------------------------------------------------

unmatched_c8 = c8.loc[
    ~c8["c8_c14_lifecycle_matched"]
].copy()

unmatched_columns = [
    "canonical_bill_key",
    "congress",
    "normalized_hb_bill_id",
    "bill_number",
    "date_filed_harmonized",
    "date_first_stage_harmonized",
    "title_harmonized",
    "author_harmonized",
    "primary_committee_harmonized",
    "status_text_harmonized_final",
    "republic_act_no_harmonized",
    "source_period",
    "source_dataset",
]

unmatched_c8[
    unmatched_columns
].to_csv(
    UNMATCHED_C8_C14_FILE,
    index=False,
    date_format="%Y-%m-%d",
)

key_audit = pd.DataFrame(
    {
        "metric": [
            "c8_c14_base_rows",
            "c8_c14_lifecycle_rows",
            "c8_c14_lifecycle_matched_rows",
            "c8_c14_lifecycle_unmatched_rows",
            "c15_c20_rows",
            "combined_rows",
            "combined_unique_canonical_bill_keys",
            "combined_duplicate_canonical_bill_keys",
            "combined_missing_canonical_bill_keys",
        ],
        "value": [
            len(c8_base),
            len(c8_lifecycle),
            int(
                c8[
                    "c8_c14_lifecycle_matched"
                ].sum()
            ),
            int(
                (
                    ~c8[
                        "c8_c14_lifecycle_matched"
                    ]
                ).sum()
            ),
            len(c15),
            len(combined),
            combined[
                "canonical_bill_key"
            ].nunique(),
            int(
                combined[
                    "canonical_bill_key"
                ].duplicated()
                .sum()
            ),
            int(
                combined[
                    "canonical_bill_key"
                ].isna()
                .sum()
            ),
        ],
    }
)

key_audit.to_csv(
    KEY_AUDIT_FILE,
    index=False,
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
        n_became_law=(
            "became_law_harmonized",
            "sum",
        ),
        n_chronology_issues=(
            "house_chronology_issue",
            "sum",
        ),
        earliest_filing=(
            "date_filed_harmonized",
            "min",
        ),
        latest_filing=(
            "date_filed_harmonized",
            "max",
        ),
    )
    .reset_index()
)

inventory.to_csv(
    INVENTORY_FILE,
    index=False,
    date_format="%Y-%m-%d",
)

schema_descriptions = {
    "canonical_bill_key": "Stable cross-period key in the form Congress_HB#####.",
    "congress": "Numbered Congress.",
    "normalized_hb_bill_id": "Normalized House bill ID, e.g. HB00065.",
    "bill_number": "Numeric House bill number.",
    "date_filed_harmonized": "Harmonized House filing date.",
    "date_first_stage_harmonized": "First recorded House processing-stage date.",
    "date_first_stage_definition": "Source-specific definition of the first-stage date.",
    "date_first_stage_source": "Source or recovery method for first-stage date.",
    "date_house_urgent_harmonized": "House urgency date where available.",
    "date_house_second_read_harmonized": "House second-reading approval date where available.",
    "date_house_third_read_harmonized": "House third-reading approval date where available.",
    "date_house_to_senate_transmission_harmonized": "House-to-Senate transmission date where available.",
    "date_senate_receipt_harmonized": "Senate receipt date where available.",
    "date_enactment_harmonized": "Enactment/Republic Act date where available.",
    "title_harmonized": "House bill title where available.",
    "author_harmonized": "Canonical principal author where available.",
    "primary_committee_harmonized": "Primary House referral committee.",
    "secondary_committee_harmonized": "Secondary House committee where available.",
    "third_committee_harmonized": "Third House committee where available.",
    "committee_report_no_harmonized": "House committee report number where available.",
    "submitting_committees_harmonized": "Committees submitting report where available.",
    "committee_actions_harmonized": "Preserved House committee action text where available.",
    "status_text_harmonized_final": "Harmonized House bill status text.",
    "republic_act_no_harmonized": "Republic Act number where available.",
    "related_bill_no_harmonized": "Related House bill number where available.",
    "senate_bill_no_harmonized": "Senate bill counterpart where available.",
    "mother_bill_status_harmonized": "Mother-bill status where available.",
    "substituted_by_harmonized": "House substitution destination where available.",
    "significance_harmonized": "National/local bill significance where available.",
    "reached_house_first_stage": "First recorded House processing stage observed.",
    "reached_house_second_read": "Second-reading date observed.",
    "reached_house_third_read": "Third-reading date observed.",
    "first_stage_chronology_issue": "First-stage date occurs before filing date.",
    "house_chronology_issue": "Any retained or derived chronology issue.",
    "second_to_third_duration_eligible": "Second and third dates observed in nonnegative order.",
    "house_third_read_chronology_valid": "Third-reading chronology valid where assessable.",
    "chronology_requires_review": "Source pipeline marks chronology for review.",
    "became_law_harmonized": "Enactment indicator as available from source.",
    "outcome_harmonized": "Outcome label where available.",
    "first_read_source_detail": "Detailed source/method for first-reading date.",
    "second_read_source_detail": "Detailed source/method for second-reading date.",
    "third_read_source_detail": "Detailed source/method for third-reading date.",
    "third_read_recovery_method": "Third-reading recovery method where applicable.",
    "third_read_recovery_source": "Third-reading recovery source where applicable.",
    "third_read_observability": "Third-reading observability classification where available.",
    "third_read_expected": "Third reading expected given lifecycle evidence where available.",
    "third_read_observed": "Third reading observed.",
    "third_read_unresolved_expected": "Third reading expected but unresolved where available.",
    "c8_c14_lifecycle_matched": "C8–C14 universe bill matched to validated lifecycle supplement.",
    "source_period": "Source Congress range.",
    "source_dataset": "Source dataset label.",
    "source_file_base": "Base source file path.",
    "source_file_lifecycle": "Lifecycle source file path where applicable.",
    "source_file_base_sha256": "SHA-256 checksum of base source file.",
    "source_file_lifecycle_sha256": "SHA-256 checksum of lifecycle source file where applicable.",
    "source_type": "Source/provenance classification.",
    "source_repository": "Repository source where applicable.",
    "source_git_commit": "Git commit where applicable.",
}

schema = pd.DataFrame(
    {
        "column": common_columns,
        "description": [
            schema_descriptions.get(
                column,
                "",
            )
            for column in common_columns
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
print(KEY_AUDIT_FILE)
print(INVENTORY_FILE)
print(UNMATCHED_C8_C14_FILE)
print(SCHEMA_FILE)
