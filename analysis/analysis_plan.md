# Analysis Plan

## Decision supported

Whether a monthly valuation dataset is ready to move from transformation completion into financial-control review and BI consumption.

## Questions

- Does each model-point valuation reconcile to the ledger within an illustrative $250 tolerance?
- Which product and period combinations warrant targeted investigation?
- Are abnormal source-to-reported movements visible before reporting refresh?
- Can each reporting run be traced across source, transformation, and reporting layers?

## EDA and control coverage

The workflow profiles record counts by run, missing comparator records, reconciliation-difference distribution, variance-rate distribution, product/legal-entity segments, freshness distribution, exception severity, and open-versus-resolved queue aging proxy. Outliers are evaluated at model-point/run grain and summarized only after the detailed check.

## Control design

The scorecards distinguish reconciliation exceptions (> $250 absolute difference) from valuation movement anomalies (>2% source-to-reported movement). Both thresholds are illustrative and would be calibrated through finance, actuarial, and control-owner review.

