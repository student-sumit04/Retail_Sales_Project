# Online Retail Sales Project

I built this project to answer a question a retailer might ask after looking at a year of orders: which customers come back, and what should the business look at if it wants more repeat orders?

I used the public [UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online%2Bretail). It contains 541,909 item-level transaction rows from a UK online gift shop, dated from December 2010 to December 2011. A row is one product on an invoice. The data includes invoice number, product code and description, quantity, date, unit price, customer ID and country. UCI shares the data under the [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/).

This is a learning project using historical data. It should not be read as a picture of the shop or its customers today.

## What I did

I cleaned the workbook with Python and pandas, used DuckDB SQL to answer the main questions, and made a small dashboard with Streamlit and Plotly. The dashboard lets you look at:

- sales by month;
- the products with the highest sales value;
- how many customers placed one order, two orders, and so on;
- the countries with the highest sales value.

The analysis also creates customer-level totals, order counts and recency. The source data uses GBP, so all sales amounts in the project stay in GBP. They are sales values, not profit; there is no cost information in the dataset.

## What I found

After applying the cleaning rules below, the analysis includes 13 months of sales and 4,338 customers with an ID. Recorded sales total about GBP 8.91 million. Around 65.6% of identified customers placed at least two orders during the period. The top 10% of customers by spend accounted for about 61.4% of sales.

November 2011 was the highest-sales month, at about GBP 1.16 million. February 2011 was the lowest, at about GBP 447,000. Among the product descriptions, *PAPER CRAFT, LITTLE BIRDIE*, *REGENCY CAKESTAND 3 TIER*, and *WHITE HANGING HEART T-LIGHT HOLDER* ranked highest by sales value.

These results give the business a few things to investigate. For example, it could check whether customers who have not ordered recently are less likely to return, and whether top-selling products also appear in repeat orders. The data alone cannot tell us that a discount or reminder will bring customers back. I would test a campaign with a comparison group before recommending that the business roll it out.

The numbers above are produced by the scripts in this project. If you change the source data or cleaning rules, run the analysis again so the report matches the new results.

## How I treated the data

The preparation script keeps the downloaded workbook in `data/raw/` and creates two Parquet files in `data/processed/`: one with all source rows and one with the sales rows used for analysis. Invoice numbers and product codes are stored as text because the workbook mixes codes made of numbers with codes that contain letters.

For the sales analysis, I removed cancellation invoices (invoice numbers beginning with `C`), rows without a date, customer ID or product description, and lines with zero or negative quantity or unit price. Negative quantities include returned items, so returns are not counted as sales. Each remaining line's sales value is `quantity x unit price`.

Here are the main definitions I used:

- Order: a distinct invoice number.
- Repeat customer: a customer with at least two different invoices in the dataset.
- Recency:days between the customer's latest valid order and the latest order date anywhere in the dataset.
- Top 10% share:the sales value for the top 10% of customers by spend divided by total sales value.
- Monthly sales: the sum of valid line sales, grouped by invoice month.

Rows without a customer ID are excluded from customer comparisons. The monthly totals shown here also exclude them because the dashboard and analysis use the same prepared sales file. This means the monthly totals may be lower than a calculation that includes every valid transaction, including transactions with no customer ID.

## Run it on your computer

Open PowerShell in the project folder and run each command in order. Wait for each one to finish before entering the next:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/prepare_data.py
python src/analyze.py
streamlit run app.py
```

The first preparation run downloads the UCI workbook (about 23 MB), so it may take a little while. When Streamlit starts, open the Local URL printed in PowerShell, usually `http://localhost:8501`. Keep that terminal window open while using the dashboard. Press Ctrl+C in the same window to stop it.

If the page says the prepared dataset is missing, run `python src/prepare_data.py` from the project folder and refresh the browser. If a command reports an error, stop and fix that step before running the next one.

On Mac or Linux, use `source .venv/bin/activate` instead of the PowerShell activation command.

## Files you may want to look at

- `app.py` contains the dashboard.
- `src/prepare_data.py` downloads and cleans the workbook.
- `src/analyze.py` runs the summaries and writes the decision brief.
- `sql/analysis.sql` contains example DuckDB queries for monthly sales, customer value and top products.
- `reports/decision_brief.md` is the one-page summary generated from the data.
- The other files in `reports/` are CSV summaries for monthly sales, customers, products and countries.

The raw workbook and generated data files are kept out of Git. They can be recreated by running the scripts, which keeps the project itself smaller and easier to share.

## What this data cannot tell us

The records cover one shop and end in 2011, so the patterns may not match current shopping behavior. There is no information about product costs, marketing, customer acquisition or which customers saw an offer. That means I cannot calculate profit, explain why sales changed, or prove that a product or campaign caused a customer to return. The first and last months could also be partial periods.

If this were a real business question, I would ask for more recent data, check profit and promotion costs, and test any customer campaign with a group that does not receive it. I chose this project because it let me practice the full path from raw data to a recommendation, while being clear about the limits of the answer.
