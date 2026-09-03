# Input data

This directory is intentionally excluded from version control because it contains large source CSV files.

Expected files:

```text
canonical_house_bill.csv
house_milestone_analysis_c15_c20_ph_bill.csv
```

## Sources

### C8–C14 canonical source

`canonical_house_bill.csv` is the local canonical House-bill foundation for Congresses 8–14.

### C15–C20 source

`house_milestone_analysis_c15_c20_ph_bill.csv` is a local derivative built from the `jpaulfernandez/ph-bill` repository snapshot.

The local source snapshot used:

```text
Repository: jpaulfernandez/ph-bill
Git commit: 7abf83119a0395230ad6dd26f3d0381816264785
```

## Do not overwrite source inputs

The build scripts should read these files and write new outputs to `derived/` and `audits/`.
