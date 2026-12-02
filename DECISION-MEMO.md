# Decision memo — Black Friday & Cyber Week Sales 2023-2025

**Question:** Where did holiday sales grow, and where did discounts and returns eat the profit?
**Data:** Black Friday & Cyber Week Sales 2023-2025, GenerateRealData, CC BY 4.0.
408,000 purchases, 2023-2025. **Fully synthetic, fictional brands — this proves
method, not a real retailer's results.**
**Dashboard:** Power BI, 1 page, 4 KPIs, Revenue by year, Revenue by event day,
Return Rate by category, Purchases by channel. File: `powerbi/black-friday-sales-2023-2025.pbix`.

## Findings (verified on the full file in Power BI)

- **Total: $79.40M revenue, 408,000 purchases, 28.05% average discount, 21% return rate.**
- Growth: 2023 $23.6M -> 2024 $26.4M -> 2025 $29.4M. Steady growth every year.
- Black Friday is the biggest day, and the most discounted (38% average discount).
  Cyber Monday is second on revenue, at 32.7% average discount.
- Channel: App 36.9%, Web 42.6%, Store 20.5% of purchases. Black Friday is the
  most in-store day (about 34% in-store in the sample), Thanksgiving almost entirely online.
- Returns are the profit leak: Apparel returns about 41% in the full data
  (39.5% in the 1,000-row sample), Smart Home about 7%. Deeper discounts return
  more: 20-29% discount -> about 13% returned; 50%+ -> about 32% returned.
- Top revenue products are laptops and 4K TVs (Orbitek, Lumora, Voltrix, Nexwave).

## Decisions / recommendations

1. **Cap deep discounts on Apparel.** It is the highest-return category and the
   most discount-sensitive. A 50%+ discount there is mostly returned revenue.
2. **Protect Black Friday store staffing.** It is the only day with a large
   in-store share; online-only planning would miss it.
3. **Keep Cyber Monday online-first.** It is the second-biggest day and
   mostly Web/App, so put the fulfilment capacity there.
4. **Do not chase discount depth for growth.** Revenue grew while average
   discount stayed near 28%; growth came from more purchases, not deeper cuts.

## What I did (pipeline)

Raw Kaggle CSV (bronze, never edited) -> Python clean + validate
(money rules, 8 checks pass) -> SQL, 10 questions (group by, LAG, ROW_NUMBER,
pivot) -> Power BI DAX measures (Revenue, Purchases, Avg Discount %, Return Rate %)
-> 1-page dashboard -> this memo. Scheduled refresh via OneDrive + Power BI
Service; auto pipeline script `python/auto_pipeline.py` filters by date,
cleans, aggregates and plots with one command.

## Limitations

- Synthetic data: patterns are built in by the generator, so findings must
  not be presented as real retail evidence.
- No December holiday sales in the data; the season ends with Cyber Week.
- `customer_id` is not a consistent customer across rows; no per-customer analysis.
- `return_reason` and `customer_rating` give away returns; drop them before
  any return-prediction model.
