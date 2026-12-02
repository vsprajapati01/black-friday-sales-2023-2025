"""Industry-style auto pipeline (laptop version) — Black Friday sales.

What it does, end to end, with one command:
  python3 python/auto_pipeline.py --start 2024-11-25 --end 2024-12-01

  1. INGEST (bronze): reads only the rows in your date range, in chunks,
     never loads the whole file. On a 1-billion-row file you would use the
     same code against a partitioned Parquet / DuckDB file, not a CSV.
  2. CLEAN (silver): types, null rules, money rules (unit/list/discount,
     line/order totals), drop only rows that break a money rule.
  3. AGGREGATE (gold): daily revenue, purchases, avg discount, return rate.
  4. PLOT (auto): saves output/daily_revenue_<start>_to_<end>.png

Run it with no dates and it uses the full range in the file.
"""
import argparse, pathlib, sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "purchases.csv"
if not SRC.exists():
    SRC = ROOT / "data" / "sample-purchases.csv"

p = argparse.ArgumentParser()
p.add_argument("--start", default=None, help="YYYY-MM-DD, inclusive")
p.add_argument("--end", default=None, help="YYYY-MM-DD, inclusive")
p.add_argument("--chunksize", type=int, default=100_000)
a = p.parse_args()

start = pd.to_datetime(a.start) if a.start else None
end = pd.to_datetime(a.end) if a.end else None
print(f"source: {SRC.name}  range: {a.start or 'all'} to {a.end or 'all'}  chunk: {a.chunksize:,}")

kept, dropped, total = [], 0, 0
for chunk in pd.read_csv(SRC, parse_dates=["order_date"], chunksize=a.chunksize):
    total += len(chunk)
    # 1. time filter FIRST, before cleaning — this is what makes 1B rows feasible
    if start is not None:
        chunk = chunk[chunk.order_date >= start]
    if end is not None:
        chunk = chunk[chunk.order_date <= end]
    if chunk.empty:
        continue
    # 2. clean: money rules, within $0.01 (see README for the 50% / .99 rounding note)
    ok = ((chunk.list_price * (1 - chunk.discount_pct / 100) - chunk.unit_price).abs() <= 0.01) & \
         ((chunk.unit_price * chunk.quantity).round(2) == chunk.line_total) & \
         ((chunk.line_total - chunk.coupon_savings).round(2) == chunk.order_total)
    dropped += int((~ok).sum())
    kept.append(chunk[ok])

if not kept:
    print("No rows in that date range. Check the dates — data runs Nov 1 to early Dec each year, 2023-2025.")
    sys.exit(1)
df = pd.concat(kept, ignore_index=True)
print(f"scanned: {total:,} rows  kept in range & clean: {len(df):,}  dropped (bad money rules): {dropped}")

# 3. gold: daily aggregates
daily = df.groupby("order_date").agg(
    purchases=("purchase_id", "count"),
    revenue_usd=("order_total", "sum"),
    avg_discount_pct=("discount_pct", "mean"),
    return_rate_pct=("is_returned", lambda s: s.mean() * 100),
).reset_index()
daily["revenue_usd"] = daily["revenue_usd"].round(2)
daily["avg_discount_pct"] = daily["avg_discount_pct"].round(1)
daily["return_rate_pct"] = daily["return_rate_pct"].round(1)
out_csv = ROOT / "output" / f"daily_{a.start or 'all'}_to_{a.end or 'all'}.csv"
daily.to_csv(out_csv, index=False)
print(f"gold table: {out_csv}  ({len(daily)} days, total revenue ${daily.revenue_usd.sum():,.2f})")
print(daily.to_string(index=False))

# 4. auto plot: revenue bars + return rate line
fig, ax1 = plt.subplots(figsize=(10, 5))
ax1.bar(daily.order_date, daily.revenue_usd, color="#2563eb")
ax1.set_ylabel("Revenue ($)")
ax1.set_title(f"Daily revenue — {a.start or 'all'} to {a.end or 'all'}")
ax1.tick_params(axis="x", rotation=30)
ax2 = ax1.twinx()
ax2.plot(daily.order_date, daily.return_rate_pct, color="#dc2626", marker="o")
ax2.set_ylabel("Return rate (%)", color="#dc2626")
fig.tight_layout()
out_png = ROOT / "output" / f"daily_revenue_{a.start or 'all'}_to_{a.end or 'all'}.png"
fig.savefig(out_png, dpi=150)
print(f"plot: {out_png}")
