# Black Friday & Cyber Week Sales, 2023-2025 — End-to-End Data Analysis

**Business question:** Where did holiday sales grow, and where did discounts and returns eat the profit?

**Dataset:** Black Friday & Cyber Week Sales 2023-2025, GenerateRealData, CC BY 4.0.
408,000 purchases, 2023-2025. One wide table, `purchases` (30 columns).
**Important, state this in interviews:** the data is fully synthetic with fictional
brands — it proves method, not a real retailer's results. Source:
https://www.kaggle.com/datasets/generaterealdata/black-friday-and-cyber-week-sales/data

**What is in this folder now (Step 1 done):**
- `data/sample-purchases.csv` — the public 1,000-row sample (full file is 408,000 rows)
- `data/purchases_clean.csv` — cleaned output from `python/clean_validate.py`
- `sql/schema.sql` — the 30-column `purchases` table (PostgreSQL)
- `sql/questions.sql` — the 10 starter SQL questions (group by, LAG, ROW_NUMBER, pivot)
- `sql/checks.sql` — the 23 rule checks from the dataset authors
- `python/clean_validate.py` — cleaning + validation, run it with `python3 python/clean_validate.py`

**Validation on the 1,000-row sample (all 8 checks pass):**
- Rows: 1,000, 2023-11-01 to 2025-12-04, years 2023/2024/2025
- Revenue by year: 2023 $65,200.58 (282 rows), 2024 $73,770.92 (342), 2025 $80,130.53 (376)
- Overall return rate 20.0%, average discount 27.7%
- Note: `unit_price` matches `list_price - discount` within $0.01 — at exactly 50%
  discount on a .99 price the data truncates the half-cent (e.g. $125.99 x 50% = $62.99,
  not $63.00). 7 of 1,000 rows, max diff $0.01. Not a data error, just a rounding rule.

**Next steps:**
1. **You:** download the full file from Kaggle (CSV or SQLite) and upload it here.
   I will drop it in as `data/purchases.csv` and re-run the same script — no code changes.
2. SQL: run `sql/questions.sql` in DuckDB/PostgreSQL, save the 10 answers.
3. Power BI: 1-page dashboard — revenue by year/event day, return rate by category,
   discount vs returns, channel mix. DAX measures for revenue, return rate, avg discount.
4. Decision memo: 1 page — what to do about deep discounts and apparel returns, with numbers.
5. GitHub + portfolio: publish this folder as-is, README first.

**Stack:** Python (pandas) → SQL → Power BI. Fits the data-analytics-stack plan:
a tool goes on the resume only after its proof project is live.

## SQL answers (1,000-row sample, `sql/answers.md`, run with `python3 python/run_sql.py`)
- Black Friday is the biggest day: $49,722 revenue, 260 purchases, 38.0% avg discount.
  Cyber Monday $36,884 (32.7%), Black Friday weekend $37,919 (25.8%).
- Growth: 2023 $65,201 -> 2024 $73,771 (+13.1%) -> 2025 $80,131 (+8.6%).
- Returns: Apparel 39.5% (highest), Smart Home 6.9% (lowest).
- Discount vs returns: 20-29% discount -> 12.6% returned; 50%+ -> 31.8% returned.
  Deeper discounts really do come back.
- Top revenue product: Orbitek Laptop, $13,835 (13 purchases).
- Channel: Black Friday is 34.2% in-store, the highest store share; Thanksgiving only 8.9%.
- Delivery: Standard shipping 6.9 days on busy days vs 5.6 otherwise.
- Note: the starter queries are written for SQLite. On DuckDB/PostgreSQL the
  `AVG(channel = 'Web')` style needs a cast to integer and `/` needs `//` for
  integer division — `python/run_sql.py` handles that, `sql/questions.sql` is unchanged.

## Power BI dashboard (full 408,000-row file, verified on Vishal's laptop)
- **Revenue $79.40M, Purchases 408K, Avg Discount 28.05%, Return Rate 21%**
- Charts: Revenue by year, Revenue by event day, Return Rate by category, Purchases by channel
- Slicers: year, event_day, product_category
- DAX: `Revenue = SUM(purchases[order_total])`, `Purchases = COUNTROWS(purchases)`,
  `Avg Discount % = AVERAGE(purchases[discount_pct])`,
  `Return Rate % = DIVIDE(CALCULATE(COUNTROWS(purchases), purchases[is_returned] = 1), COUNTROWS(purchases))`
- `.pbix` file: `powerbi/black-friday-sales-2023-2025.pbix` (save it from Power BI Desktop)
- Scheduled refresh: see SCHEDULED-REFRESH-GUIDE.md (OneDrive + Power BI Service)
