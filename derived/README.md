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

## Version v3.1 integrity record

```text
Dataset file: canonical_house_bill_lifecycle_c8_c20_v3_1.csv
Coverage: 8th–20th Congresses, 1987–2026
Records: 96,433 House bills
Columns: 58
Size: 98,316,947 bytes
SHA-256: df21b535544e429549836d5226497d5907f8e5a8aed30fcea91f3740110325ab
Git release tag: v3.1
```
