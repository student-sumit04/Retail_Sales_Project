"""Download and prepare the UCI Online Retail data for analysis."""

from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"
ZIP_PATH = RAW_DIR / "online_retail.zip"
SOURCE_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def download_source() -> Path:
    """Download the original UCI archive once and return the workbook path."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    workbooks = list(RAW_DIR.glob("*.xlsx"))
    if workbooks:
        return workbooks[0]
    if not ZIP_PATH.exists():
        print("Downloading the UCI Online Retail workbook (about 23 MB)...")
        urlretrieve(SOURCE_URL, ZIP_PATH)
    with ZipFile(ZIP_PATH) as archive:
        workbook_name = next(n for n in archive.namelist() if n.lower().endswith(".xlsx"))
        archive.extract(workbook_name, RAW_DIR)
        extracted = RAW_DIR / workbook_name
    return extracted


def prepare() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    source = download_source()
    raw = pd.read_excel(source, engine="openpyxl")
    raw.columns = [str(c).strip().lower().replace(" ", "_") for c in raw.columns]

    # Keep the source rows intact for auditability; sales analysis excludes
    # cancellations, returns, invalid quantities/prices and unusable dates.
    # Excel mixes numeric and text invoice/product codes; treat identifiers as
    # strings so Parquet has a stable type and leading zeros remain meaningful.
    raw["invoiceno"] = raw["invoiceno"].astype("string").str.strip()
    raw["stockcode"] = raw["stockcode"].astype("string").str.strip()
    raw["invoicedate"] = pd.to_datetime(raw["invoicedate"], errors="coerce")
    raw["customerid"] = raw["customerid"].astype("Int64")
    raw["invoice_no"] = raw["invoiceno"].astype("string").str.strip()
    raw["country"] = raw["country"].astype("string").str.strip()
    raw["description"] = raw["description"].astype("string").str.strip()
    raw["revenue_gbp"] = raw["quantity"] * raw["unitprice"]
    raw["is_cancellation"] = raw["invoice_no"].str.upper().str.startswith("C", na=False)

    raw.to_parquet(OUT_DIR / "transactions_all.parquet", index=False)
    sales = raw.loc[
        (~raw["is_cancellation"])
        & raw["invoicedate"].notna()
        & raw["customerid"].notna()
        & raw["stockcode"].notna()
        & raw["quantity"].gt(0)
        & raw["unitprice"].gt(0)
        & raw["description"].notna()
        & raw["description"].ne("")
    ].copy()
    sales = sales.rename(columns={"invoiceno": "invoice_no_original"})
    sales.to_parquet(OUT_DIR / "sales.parquet", index=False)
    print(f"Saved {len(raw):,} source rows and {len(sales):,} valid sales lines.")
    print(f"All rows: {OUT_DIR / 'transactions_all.parquet'}")
    print(f"Sales lines: {OUT_DIR / 'sales.parquet'}")


if __name__ == "__main__":
    prepare()
