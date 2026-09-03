# Derived data

This directory is excluded from version control because the generated CSVs may be large.

The principal output is:

```text
canonical_house_bill_lifecycle_c8_c20_v3_1.csv
```

## Dataset scope

```text
Congresses: 8–20
Years: 1987–2026
House-bill records: 96,433
Unique canonical bill keys: 96,433
```

## Build sequence

```bash
python scripts/build_harmonized_house_c8_c20_v2.py
python scripts/audit_c8_c14_lifecycle_coverage_v2.py
python scripts/build_c8_c14_lifecycle_supplement.py
python scripts/build_house_lifecycle_c8_c20_v3.py
python scripts/build_house_lifecycle_c8_c20_v3_1.py
```

Generated audit files are retained in `audits/`.
