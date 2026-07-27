# Data Dictionary

| Table | Grain | Key fields | Purpose |
|---|---|---|---|
| `model_points.csv` | model point | `model_point_id` | Product and legal-entity context. |
| `assumption_sets.csv` | month/product | `valuation_date`, `product_code` | Approved illustrative valuation inputs. |
| `valuation_staging.csv` | model point/run | `run_id`, `model_point_id` | Warehouse/lake staging and reported liability. |
| `general_ledger_extract.csv` | model point/run | `run_id`, `model_point_id` | Ledger comparator for reconciliation. |
| `pipeline_runs.csv` | valuation run | `run_id` | Azure SQL → Databricks → reporting-layer lineage. |
| `control_exceptions.csv` | control exception | `exception_id` | Triage queue, severity, status, and ownership. |

Amounts are fictional currency-like units. `variance_amount` is reported minus source liability; `recon_difference` is created in the analysis as reported minus ledger liability.

