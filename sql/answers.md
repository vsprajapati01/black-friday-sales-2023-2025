# SQL Answers — Black Friday & Cyber Week Sales 2023-2025 (1,000-row sample)

## Q1
```sql
SELECT event_day, COUNT(*) AS purchases, ROUND(SUM(order_total)) AS revenue_usd, ROUND(AVG(discount_pct), 1) AS avg_discount_pct
FROM purchases GROUP BY event_day ORDER BY revenue_usd DESC;
```

| event_day | purchases | revenue_usd | avg_discount_pct |
| --- | --- | --- | --- |
| Black Friday | 260 | 49722.0 | 38.0 |
| Black Friday weekend | 170 | 37919.0 | 25.8 |
| Cyber Monday | 192 | 36884.0 | 32.7 |
| Early November | 118 | 32197.0 | 10.9 |
| Cyber Week | 113 | 28451.0 | 21.2 |
| Thanksgiving week | 91 | 25236.0 | 18.1 |
| Thanksgiving | 56 | 8693.0 | 32.8 |

## Q2
```sql
SELECT year, COUNT(*) AS purchases, ROUND(SUM(order_total)) AS revenue_usd,
       ROUND(100.0 * SUM(order_total) / LAG(SUM(order_total)) OVER (ORDER BY year) - 100, 1) AS revenue_growth_pct
FROM purchases GROUP BY year ORDER BY year;
```

| year | purchases | revenue_usd | revenue_growth_pct |
| --- | --- | --- | --- |
| 2023 | 282 | 65201.0 | None |
| 2024 | 342 | 73771.0 | 13.1 |
| 2025 | 376 | 80131.0 | 8.6 |

## Q3
```sql
SELECT event_day, order_hour, purchases FROM (
    SELECT event_day, order_hour, COUNT(*) AS purchases,
           ROW_NUMBER() OVER (PARTITION BY event_day ORDER BY COUNT(*) DESC) AS rnk
    FROM purchases WHERE event_day IN ('Thanksgiving', 'Black Friday', 'Cyber Monday')
    GROUP BY event_day, order_hour)
WHERE rnk = 1;
```

| event_day | order_hour | purchases |
| --- | --- | --- |
| Thanksgiving | 18 | 8 |
| Cyber Monday | 13 | 15 |
| Black Friday | 19 | 21 |

## Q4
```sql
SELECT product_category, COUNT(*) AS purchases, ROUND(100.0 * AVG(is_returned), 1) AS return_rate_pct
FROM purchases GROUP BY product_category ORDER BY return_rate_pct DESC;
```

| product_category | purchases | return_rate_pct |
| --- | --- | --- |
| Apparel | 177 | 39.5 |
| Jewelry | 31 | 25.8 |
| Toys & Games | 100 | 18.0 |
| Home & Kitchen | 154 | 16.9 |
| Electronics | 260 | 16.9 |
| Sports & Outdoors | 72 | 13.9 |
| Books | 44 | 13.6 |
| Video Games | 52 | 13.5 |
| Beauty | 81 | 11.1 |
| Smart Home | 29 | 6.9 |

## Q5
```sql
SELECT (discount_pct // 10) * 10 AS discount_from_pct, COUNT(*) AS purchases, ROUND(100.0 * AVG(is_returned), 1) AS return_rate_pct
FROM purchases GROUP BY discount_from_pct ORDER BY discount_from_pct;
```

| discount_from_pct | purchases | return_rate_pct |
| --- | --- | --- |
| 0 | 71 | 21.1 |
| 10 | 192 | 15.1 |
| 20 | 301 | 12.6 |
| 30 | 238 | 23.9 |
| 40 | 154 | 30.5 |
| 50 | 44 | 31.8 |

## Q6
```sql
SELECT event_day,
       ROUND(100.0 * AVG((channel = 'Web')::INTEGER), 1) AS web_pct,
       ROUND(100.0 * AVG((channel = 'App')::INTEGER), 1) AS app_pct,
       ROUND(100.0 * AVG((channel = 'Store')::INTEGER), 1) AS store_pct
FROM purchases GROUP BY event_day ORDER BY store_pct DESC;
```

| event_day | web_pct | app_pct | store_pct |
| --- | --- | --- | --- |
| Black Friday | 31.9 | 33.8 | 34.2 |
| Black Friday weekend | 37.6 | 37.6 | 24.7 |
| Cyber Monday | 51.6 | 34.4 | 14.1 |
| Early November | 42.4 | 44.1 | 13.6 |
| Cyber Week | 50.4 | 38.1 | 11.5 |
| Thanksgiving | 44.6 | 46.4 | 8.9 |
| Thanksgiving week | 49.5 | 44.0 | 6.6 |

## Q7
```sql
SELECT product_name, product_category, COUNT(*) AS purchases, ROUND(SUM(order_total)) AS revenue_usd
FROM purchases GROUP BY product_name, product_category ORDER BY revenue_usd DESC LIMIT 10;
```

| product_name | product_category | purchases | revenue_usd |
| --- | --- | --- | --- |
| Orbitek Laptop | Electronics | 13 | 13835.0 |
| Lumora Laptop | Electronics | 9 | 13396.0 |
| Voltrix Laptop | Electronics | 11 | 11700.0 |
| Voltrix 4K Smart TV | Electronics | 10 | 11566.0 |
| Nexwave 4K Smart TV | Electronics | 9 | 11437.0 |
| Nexwave Laptop | Electronics | 11 | 9965.0 |
| Orbitek 4K Smart TV | Electronics | 8 | 9178.0 |
| Lumora 4K Smart TV | Electronics | 7 | 7325.0 |
| Casa Verde Robot Vacuum | Home & Kitchen | 10 | 5149.0 |
| Brightnest Robot Vacuum | Home & Kitchen | 9 | 4945.0 |

## Q8
```sql
SELECT CASE WHEN order_total >= 400 THEN '$400 or more' ELSE 'under $400' END AS order_size,
       ROUND(100.0 * AVG((payment_method = 'Buy now, pay later')::INTEGER), 1) AS pay_later_share_pct,
       ROUND(100.0 * AVG(CASE WHEN payment_method = 'Buy now, pay later' THEN is_returned END), 1) AS pay_later_return_pct,
       ROUND(100.0 * AVG(CASE WHEN payment_method <> 'Buy now, pay later' THEN is_returned END), 1) AS other_return_pct
FROM purchases GROUP BY order_size;
```

| order_size | pay_later_share_pct | pay_later_return_pct | other_return_pct |
| --- | --- | --- | --- |
| $400 or more | 14.2 | 17.6 | 14.6 |
| under $400 | 3.9 | 29.4 | 20.3 |

## Q9
```sql
SELECT fulfilment,
       ROUND(AVG(CASE WHEN event_day IN ('Black Friday', 'Black Friday weekend', 'Cyber Monday') THEN delivery_days END), 1) AS busy_days,
       ROUND(AVG(CASE WHEN event_day NOT IN ('Black Friday', 'Black Friday weekend', 'Cyber Monday') THEN delivery_days END), 1) AS other_days
FROM purchases WHERE delivery_days IS NOT NULL GROUP BY fulfilment ORDER BY busy_days;
```

| fulfilment | busy_days | other_days |
| --- | --- | --- |
| Pick up in store | 0.5 | 0.6 |
| Express shipping | 1.4 | 1.5 |
| Free 2-day shipping | 2.4 | 2.4 |
| Standard shipping | 6.9 | 5.6 |

## Q10
```sql
SELECT event_day, ROUND(100.0 * AVG(coupon_used), 1) AS coupon_share_pct,
       ROUND(AVG(CASE WHEN coupon_used = 1 THEN coupon_savings END), 2) AS avg_saving_usd
FROM purchases GROUP BY event_day ORDER BY coupon_share_pct DESC;
```

| event_day | coupon_share_pct | avg_saving_usd |
| --- | --- | --- |
| Cyber Monday | 26.6 | 20.04 |
| Black Friday | 21.9 | 20.42 |
| Thanksgiving week | 18.7 | 24.91 |
| Early November | 17.8 | 47.66 |
| Black Friday weekend | 15.3 | 28.88 |
| Cyber Week | 15.0 | 31.08 |
| Thanksgiving | 8.9 | 7.41 |
