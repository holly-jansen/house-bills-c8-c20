# Philippine House Bills, 8th–20th Congresses

A reproducible, source-traceable House-bill lifecycle dataset covering the 8th through 20th Congresses of the Philippines, spanning 1987–2026.

## Scope

The project harmonizes House-bill records across two source periods:

- **8th–14th Congresses (1987–2010):** Canonicalized historical House-bill records supplemented by validated first-, second-, and third-reading recovery work.
- **15th–20th Congresses (2010–2026):** A versioned extraction layer from the `jpaulfernandez/ph-bill` project, which documents collection of House LEGIS result-card data.

The combined House-bill universe contains:

```text
96,433 House bills
96,433 unique canonical House-bill keys
0 duplicate canonical keys
```

## Canonical identifier

Each House bill uses:

```text
{congress}_HB{five-digit bill number}
```

Examples:

```text
8_HB00065
14_HB07150
15_HB00001
20_HB10100
```

## Main output

The primary derived file is:

```text
derived/canonical_house_bill_lifecycle_c8_c20_v3_1.csv
```

It contains harmonized bill identity, filing dates, first processing-stage dates, second- and third-reading dates where available, committee fields, selected House-to-Senate and Republic Act references, stage indicators, timing variables, source metadata, and chronology-audit variables.

Large CSV data files are excluded from this repository by default. See `input/README.md` and `derived/README.md` for data-access and reproduction instructions.

## Source periods

| Congresses | Years | Source layer |
|---|---|---|
| C8–C14 | 1987–2010 | Canonical historical House-bill universe plus validated lifecycle recovery |
| C15–C20 | 2010–2026 | House LEGIS extraction layer from `jpaulfernandez/ph-bill` |

## Data-quality handling

The project preserves source-specific lifecycle meanings:

- C8–C14 first-stage dates may be validated first-reading dates or canonical historical referral/appearance dates.
- C15–C20 first-stage dates are House LEGIS fields labeled `Date Read`.
- Direct date-order violations are flagged rather than automatically repaired.
- Source-specific review/observability metadata are preserved separately from direct timestamp-order checks.
- Forty canonical C8–C14 bills are retained even though they are not present in the validated lifecycle supplement.

## Reproduction

Run scripts in order:

```bash
python scripts/build_harmonized_house_c8_c20_v2.py
python scripts/audit_c8_c14_lifecycle_coverage_v2.py
python scripts/build_c8_c14_lifecycle_supplement.py
python scripts/build_house_lifecycle_c8_c20_v3.py
python scripts/build_house_lifecycle_c8_c20_v3_1.py
```

## Key outputs

- `derived/canonical_house_bill_lifecycle_c8_c20_v3_1.csv`
- `audits/canonical_house_bill_lifecycle_c8_c20_inventory_v3_1.csv`
- `audits/canonical_house_bill_lifecycle_c8_c20_date_order_issues_v3_1.csv`
- `audits/canonical_house_bill_lifecycle_c8_c20_chronology_field_notes_v3_1.csv`

## Notes

This repository preserves analytical code and audit outputs. Before redistributing source or derived data, review the licensing, attribution, terms of use, and privacy implications of all underlying sources.
