-- Run with DuckDB after: python src/prepare_data.py
-- From the repository root, replace the path below if your shell differs.

-- Monthly sales trend. Amounts are in GBP and cancellations/returns are excluded.
SELECT date_trunc('month', invoicedate)::DATE AS month,
       round(sum(revenue_gbp), 2) AS revenue_gbp,
       count(DISTINCT invoice_no) AS orders,
       count(DISTINCT customerid) AS customers
FROM read_parquet('data/processed/sales.parquet')
GROUP BY 1
ORDER BY 1;

-- Customer value proxy: spend, order count and recency at the end of the data.
WITH latest AS (SELECT max(invoicedate)::DATE AS as_of_date
                FROM read_parquet('data/processed/sales.parquet'))
SELECT customerid,
       round(sum(revenue_gbp), 2) AS revenue_gbp,
       count(DISTINCT invoice_no) AS orders,
       date_diff('day', max(invoicedate)::DATE, latest.as_of_date) AS recency_days
FROM read_parquet('data/processed/sales.parquet'), latest
GROUP BY customerid, latest.as_of_date
ORDER BY revenue_gbp DESC
LIMIT 20;

-- Products ranked by sales value.
SELECT stockcode, description,
       sum(quantity) AS units,
       round(sum(revenue_gbp), 2) AS revenue_gbp
FROM read_parquet('data/processed/sales.parquet')
GROUP BY stockcode, description
ORDER BY revenue_gbp DESC
LIMIT 20;
