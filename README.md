# Valuation Data Reconciliation Quality Pack

## Motivation

Valuation reporting depends on a chain of warehouse extracts, transformation logic, ledger postings, and BI-ready measures. A small break in that chain can turn into an unexplained financial-reporting variance. This pack demonstrates an inspectable way to find exceptions early, establish their source-to-report context, and give finance and data-operations teams a shared review queue.

## What this project is

A reproducible SQL and Python analysis pack for a fictional monthly insurance valuation-control workflow. It creates source-style data, tests valuation-to-ledger agreement, highlights unusual valuation movements, and packages outputs suitable for a Power BI or Qlik semantic model.

## Why this problem matters

Finance controls need more than a single total reconciliation: reviewers need to isolate the affected model points, see product and legal-entity context, distinguish data issues from expected movement, and trace the handoff from Azure SQL-style staging through a Databricks-style transformation to reporting.

## Data or evidence used

All records are synthetic and deliberately fictional. The reproducible generator produces 19,200 valuation-staging rows, 19,200 ledger rows, 1,600 model points, 48 approved assumption records, 12 pipeline-run records, and 168 control-exception records. No company data, valuation methodology, customer information, or production result is represented.

## How the project works

1. `scripts/build_analysis.py` generates source-style tables and injects a small, documented set of reconciliation and variance exceptions.
2. `analysis/sql_checks.sql` expresses warehouse-friendly controls for reconciliation, anomalies, lineage, and SIT/UAT-style release checks.
3. The Python analysis writes BI-friendly scorecards and renders evidence for the control review.

## Outputs or views

The monthly scorecard is the operating view for finance-control review. The product view identifies where exception pressure is concentrated before a valuation sign-off.

![Monthly control rates](docs/images/monthly-control-rates.png)

*Monthly reconciliation and variance-anomaly rates; the dashed line is a review threshold, not a regulatory limit.*

![Product reconciliation risk](docs/images/product-reconciliation-risk.png)

*Product-level reconciliation exception rate used to sequence remediation and targeted SIT/UAT cases.*

## What the analysis says

The synthetic test set contains 19,200 model-point/run records. Exception rates vary by period and product because the generator adds realistic break patterns to an otherwise stable baseline. The analysis is designed to make those breaks inspectable at the model-point level rather than imply an aggregate total is sufficient evidence.

## Recommendations

1. Put reconciliation exceptions ahead of dashboard refresh completion in the sign-off sequence; a current report with unexplained ledger breaks is not decision-ready.
2. Add product-specific anomaly baselines to the semantic model so a broad movement is distinguishable from a localized outlier.
3. Persist run ID, source system, transformation version, and reporting-measure ownership as minimum lineage fields for every refresh.
4. Convert the highest-frequency exception patterns into SIT/UAT test cases before an ETL mapping or assumption-set release.

## Repository structure

```text
data/                    source-style valuation, ledger, assumption, run, and exception tables
analysis/                SQL checks, analysis plan, findings, and generated scorecards
docs/images/             rendered control-review evidence
scripts/build_analysis.py reproducible synthetic data and analysis generator
```

## How to run or inspect

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python scripts/build_analysis.py
```

The generated CSVs in `analysis/outputs/` can be loaded as dimension/fact inputs for a Power BI or Qlik model. SQL is ANSI-style pseudocode and should be adapted to the warehouse dialect before production use.

## Caveats and limitations

This is a training artifact, not an actuarial model, SOX control, production data pipeline, or evidence of any insurer's performance. Thresholds are illustrative; real valuation controls require policy, accounting, actuarial, security, and data-governance approval.

