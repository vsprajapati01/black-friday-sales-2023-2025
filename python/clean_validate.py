"""Black Friday & Cyber Week Sales 2023-2025 — cleaning + validation.
Reads data/sample-purchases.csv (1,000-row public sample) or data/purchases.csv
(full 408,000-row Kaggle file, same columns). Writes data/purchases_clean.csv
and prints a validation summary. Run: python3 python/clean_validate.py
"""
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = ROOT / "data" / "purchases.csv"
if not src.exists():
    src = ROOT / "data" / "sample-purchases.csv"
df = pd.read_csv(src, parse_dates=["order_date"])
print(f"file: {src.name}  rows: {len(df):,}  cols: {len(df.columns)}")
print(f"date range: {df.order_date.min().date()} to {df.order_date.max().date()}")
print(f"years: {sorted(df.year.unique())}  nulls total: {int(df.isna().sum().sum())}")
# rule checks (subset of the 23 in sql/checks.sql)
checks = {
    "purchase_id unique": df.purchase_id.is_unique,
    "order_hour 0-23": df.order_hour.between(0, 23).all(),
    "discount 0-70%": df.discount_pct.between(0, 70).all(),
    "unit_price = list - discount (within $0.01)": ((df.list_price * (1 - df.discount_pct / 100) - df.unit_price).abs() <= 0.01).all(),
    "line_total = unit * qty": ((df.unit_price * df.quantity).round(2) == df.line_total).all(),
    "order_total = line - coupon": ((df.line_total - df.coupon_savings).round(2) == df.order_total).all(),
    "return_reason only if returned": ((df.is_returned == 1) == df.return_reason.notna()).all(),
    "rating 1-5 or null": df.customer_rating.dropna().between(1, 5).all(),
}
for name, ok in checks.items():
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")
# derived columns, no rows dropped in the sample
df["net_revenue"] = df.order_total
df["is_discounted_deep"] = (df.discount_pct >= 30).astype(int)
out = ROOT / "data" / "purchases_clean.csv"
df.to_csv(out, index=False)
print(f"cleaned: {out}  rows: {len(df):,}")
print(df.groupby("year").order_total.agg(["count", "sum"]).round(2))
print(f"overall return rate: {df.is_returned.mean()*100:.1f}%  avg discount: {df.discount_pct.mean():.1f}%")
