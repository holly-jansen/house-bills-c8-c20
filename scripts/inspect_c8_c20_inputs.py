from pathlib import Path
import pandas as pd

ROOT = Path.home() / "Downloads" / "house_bills_c8_c20_project"
INPUT = ROOT / "input"

c8_c14_path = INPUT / "canonical_house_bill.csv"
c15_c20_path = INPUT / "house_milestone_analysis_c15_c20_ph_bill.csv"

c8_c14 = pd.read_csv(
    c8_c14_path,
    low_memory=False,
)

c15_c20 = pd.read_csv(
    c15_c20_path,
    low_memory=False,
)

print("=" * 80)
print("C8–C14 CANONICAL HOUSE MASTER")
print("=" * 80)
print("Path:", c8_c14_path)
print("Shape:", c8_c14.shape)
print("Congress range:", c8_c14["congress"].min(), "to", c8_c14["congress"].max())
print("\nRows by Congress:")
print(
    c8_c14.groupby("congress")
    .size()
    .rename("n_rows")
    .to_string()
)

print("\nColumns:")
for column in c8_c14.columns:
    print(column)

print("\nIdentifier sample:")
print(
    c8_c14[
        [
            "congress",
            "normalized_HB_bill_id",
            "filing_date_raw_canonical",
            "referral_date_raw_canonical",
            "title_canonical",
        ]
    ]
    .head(5)
    .to_string(
        index=False,
        max_colwidth=120,
    )
)

print("\n" + "=" * 80)
print("C15–C20 PH-BILL HOUSE MILESTONE LAYER")
print("=" * 80)
print("Path:", c15_c20_path)
print("Shape:", c15_c20.shape)
print("Congress range:", c15_c20["congress"].min(), "to", c15_c20["congress"].max())

print("\nRows by Congress:")
print(
    c15_c20.groupby("congress")
    .size()
    .rename("n_rows")
    .to_string()
)

print("\nColumns:")
for column in c15_c20.columns:
    print(column)

print("\nIdentifier sample:")
print(
    c15_c20[
        [
            "congress",
            "bill_no",
            "canonical_bill_key",
            "date_house_filed_ph_bill",
            "date_house_read_ph_bill",
            "house_primary_referral_ph_bill",
        ]
    ]
    .head(5)
    .to_string(
        index=False,
        max_colwidth=120,
    )
)

print("\n" + "=" * 80)
print("KEY CHECKS")
print("=" * 80)

c8_c14["canonical_bill_key"] = (
    c8_c14["congress"]
    .astype("Int64")
    .astype("string")
    + "_"
    + c8_c14["normalized_HB_bill_id"]
    .astype("string")
)

print(
    "C8–C14 duplicated Congress + HB ID:",
    int(
        c8_c14.duplicated(
            subset=[
                "congress",
                "normalized_HB_bill_id",
            ]
        ).sum()
    )
)

print(
    "C8–C14 duplicated canonical keys:",
    int(
        c8_c14["canonical_bill_key"]
        .duplicated()
        .sum()
    )
)

print(
    "C15–C20 duplicated canonical keys:",
    int(
        c15_c20["canonical_bill_key"]
        .duplicated()
        .sum()
    )
)

all_keys = pd.concat(
    [
        c8_c14["canonical_bill_key"],
        c15_c20["canonical_bill_key"],
    ],
    ignore_index=True,
)

print(
    "Overlapping keys across C8–C14 and C15–C20:",
    int(
        all_keys.duplicated()
        .sum()
    )
)

print(
    "Combined expected rows:",
    len(c8_c14) + len(c15_c20)
)
