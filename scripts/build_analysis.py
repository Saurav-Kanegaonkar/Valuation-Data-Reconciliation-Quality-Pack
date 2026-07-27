"""Generate synthetic valuation-control source tables and reproducible analysis outputs.

The data models a monthly valuation reporting chain; it is intentionally fictional and
does not represent Manulife data, systems, policies, or results.
"""
from pathlib import Path
import csv
import random
from datetime import date, timedelta
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT, IMG = ROOT / "data", ROOT / "analysis" / "outputs", ROOT / "docs" / "images"
random.seed(71)

def write_rows(name, header, rows):
    with (DATA / name).open("w", newline="") as f:
        writer = csv.writer(f); writer.writerow(header); writer.writerows(rows)

def make_data():
    products = [("TERM", "Term Life"), ("WL", "Whole Life"), ("ANN", "Annuity"), ("LTC", "Long-Term Care")]
    entities = [("US01", "US Individual"), ("CA01", "Canada Individual"), ("US02", "US Group")]
    model_rows = []
    for i in range(1, 1601):
        product, product_name = products[(i - 1) % len(products)]
        entity, entity_name = entities[(i - 1) % len(entities)]
        model_rows.append([f"MP{i:05d}", product, product_name, entity, entity_name, 35 + i % 42, "active"])
    write_rows("model_points.csv", ["model_point_id","product_code","product_name","legal_entity","entity_name","issue_age","status"], model_rows)
    assumptions = []
    for month in range(1, 13):
        for product, _ in products:
            assumptions.append([f"2026-{month:02d}-28", product, round(0.017 + month*.0001 + (len(product)%3)*.0007,5), round(.028 + month*.00008,5), "approved"])
    write_rows("assumption_sets.csv", ["valuation_date","product_code","discount_rate","lapse_rate","approval_status"], assumptions)
    staging, ledger, runs, exceptions = [], [], [], []
    start = date(2026,1,28)
    for month in range(12):
        val_date = start + timedelta(days=28*month)
        run_id = f"VAL-2026-{month+1:02d}"
        runs.append([run_id, val_date.isoformat(), "Azure SQL staging", "Databricks valuation", "Power BI semantic model", "completed", 94 + (month % 5)])
        for i in range(1, 1601):
            product = products[(i - 1) % 4][0]; entity = entities[(i - 1) % 3][0]
            base = 95000 + (i % 130)*210 + month*135 + (i%7)*80
            source = round(base * (1 + random.uniform(-.025,.025)),2)
            variance = random.uniform(-.003,.003)
            if (i + month*17) % 197 == 0: variance += random.choice([-.045,.052,.068])
            reported = round(source*(1+variance),2)
            staging.append([run_id, val_date.isoformat(), f"MP{i:05d}", product, entity, source, reported, round(reported-source,2), "loaded"])
            # 1.3% intentional recon differences and rare null lineage
            ledger_amt = round(reported + (random.choice([-1,1])*random.uniform(350,1600) if (i+month)%79==0 else random.uniform(-35,35)),2)
            ledger.append([run_id, val_date.isoformat(), f"MP{i:05d}", entity, ledger_amt, "GL_VAL_LIAB", "posted"])
        for k in range(1, 15):
            severity = "high" if k <= 3 else ("medium" if k <= 8 else "low")
            exceptions.append([f"EX-{month+1:02d}-{k:02d}", run_id, val_date.isoformat(), severity, ["reconciliation","outlier","completeness","lineage"][k%4], "open" if k%3 else "resolved", "FINCTRL" if k%2 else "DATAOPS"])
    write_rows("valuation_staging.csv", ["run_id","valuation_date","model_point_id","product_code","legal_entity","source_liability","reported_liability","variance_amount","load_status"], staging)
    write_rows("general_ledger_extract.csv", ["run_id","valuation_date","model_point_id","legal_entity","gl_liability","account_code","posting_status"], ledger)
    write_rows("pipeline_runs.csv", ["run_id","valuation_date","source_system","transformation_system","reporting_layer","status","freshness_minutes"], runs)
    write_rows("control_exceptions.csv", ["exception_id","run_id","valuation_date","severity","control_type","status","owner_team"], exceptions)

def analyze():
    v = pd.read_csv(DATA / "valuation_staging.csv")
    gl = pd.read_csv(DATA / "general_ledger_extract.csv")
    e = pd.read_csv(DATA / "control_exceptions.csv")
    p = pd.read_csv(DATA / "pipeline_runs.csv")
    m = v.merge(gl[["run_id","model_point_id","gl_liability"]], on=["run_id","model_point_id"], how="left")
    m["recon_difference"] = m.reported_liability - m.gl_liability
    m["is_recon_exception"] = m.recon_difference.abs() > 250
    m["is_variance_anomaly"] = (m.variance_amount.abs()/m.source_liability) > .02
    monthly = m.groupby("valuation_date").agg(records=("model_point_id","size"), recon_exceptions=("is_recon_exception","sum"), variance_anomalies=("is_variance_anomaly","sum"), liability=("reported_liability","sum")).reset_index()
    monthly["recon_exception_rate"] = monthly.recon_exceptions/monthly.records*100
    monthly["anomaly_rate"] = monthly.variance_anomalies/monthly.records*100
    monthly.to_csv(OUT / "monthly_control_scorecard.csv", index=False)
    by_product = m.groupby("product_code").agg(records=("model_point_id","size"), recon_exceptions=("is_recon_exception","sum"), anomaly_count=("is_variance_anomaly","sum"), avg_abs_recon_diff=("recon_difference",lambda x: x.abs().mean())).reset_index()
    by_product["recon_rate_pct"] = by_product.recon_exceptions/by_product.records*100
    by_product.to_csv(OUT / "product_exception_summary.csv", index=False)
    controls = e.groupby(["control_type","severity"]).size().unstack(fill_value=0).reset_index()
    controls.to_csv(OUT / "control_exception_queue.csv", index=False)
    # evidence one
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(10,4.8)); ax.plot(monthly.valuation_date, monthly.recon_exception_rate, marker="o", color="#0B5B59", label="Reconciliation exceptions")
    ax.plot(monthly.valuation_date, monthly.anomaly_rate, marker="s", color="#C9781F", label="Variance anomalies")
    ax.axhline(1, color="#B42318", ls="--", lw=1, label="1.0% review threshold"); ax.set_ylabel("Rate (% of model points)"); ax.set_xlabel("Valuation date"); ax.tick_params(axis="x", rotation=45); ax.legend(ncol=3, fontsize=8); ax.set_title("Monthly valuation-control exception rates"); fig.tight_layout(); fig.savefig(IMG / "monthly-control-rates.png", dpi=160); plt.close(fig)
    # evidence two
    fig, ax = plt.subplots(figsize=(9,4.8)); bars=ax.bar(by_product.product_code, by_product.recon_rate_pct, color=["#406B9C","#4B8F8C","#9B6A9C","#C9781F"])
    ax.axhline(1, color="#B42318", ls="--", lw=1); ax.set_ylabel("Reconciliation exception rate (%)"); ax.set_title("Exception concentration by valuation product")
    for b,vv in zip(bars,by_product.recon_rate_pct): ax.text(b.get_x()+b.get_width()/2,vv+.01,f"{vv:.2f}%",ha="center",fontsize=9)
    fig.tight_layout(); fig.savefig(IMG / "product-reconciliation-risk.png", dpi=160); plt.close(fig)
    pd.DataFrame([{"metric":"Model-point records tested","value":len(m)}, {"metric":"Reconciliation exceptions","value":int(m.is_recon_exception.sum())}, {"metric":"Variance anomalies","value":int(m.is_variance_anomaly.sum())}, {"metric":"Open control exceptions","value":int((e.status=='open').sum())}, {"metric":"Average pipeline freshness (minutes)","value":round(p.freshness_minutes.mean(),1)}]).to_csv(OUT / "control_kpis.csv",index=False)

if __name__ == "__main__":
    make_data(); analyze(); print("Generated source-style data, scorecards, and rendered evidence.")
