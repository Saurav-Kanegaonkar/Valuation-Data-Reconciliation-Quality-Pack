-- Illustrative SQL controls; adapt syntax, access controls, and thresholds for the target warehouse.
-- Reconciliation exception detail
SELECT v.run_id, v.valuation_date, v.model_point_id, v.product_code, v.legal_entity,
       v.reported_liability, g.gl_liability,
       v.reported_liability - g.gl_liability AS recon_difference
FROM valuation_staging v
LEFT JOIN general_ledger_extract g
  ON v.run_id = g.run_id AND v.model_point_id = g.model_point_id
WHERE g.gl_liability IS NULL OR ABS(v.reported_liability - g.gl_liability) > 250;

-- Valuation movement anomaly detail
SELECT run_id, valuation_date, model_point_id, product_code,
       source_liability, reported_liability, variance_amount,
       variance_amount / NULLIF(source_liability, 0) AS variance_pct
FROM valuation_staging
WHERE ABS(variance_amount / NULLIF(source_liability, 0)) > 0.02;

-- Source-to-report lineage completeness
SELECT p.run_id, p.source_system, p.transformation_system, p.reporting_layer, p.status,
       COUNT(v.model_point_id) AS staged_records
FROM pipeline_runs p
LEFT JOIN valuation_staging v ON p.run_id = v.run_id
GROUP BY 1,2,3,4,5
HAVING p.status <> 'completed' OR COUNT(v.model_point_id) = 0;

-- SIT/UAT release gate: no high-severity open control exception
SELECT run_id, COUNT(*) AS high_open_exceptions
FROM control_exceptions
WHERE severity = 'high' AND status = 'open'
GROUP BY 1;
