"""Load and clean the UCI Online Retail II dataset."""
import pandas as pd


def load_transactions(path: str) -> pd.DataFrame:
    """Read both yearly sheets of online_retail_II.xlsx (or a CSV export) into one table."""
    if path.endswith(".csv"):
        df = pd.read_csv(path, encoding="ISO-8859-1")
    else:
        sheets = pd.read_excel(path, sheet_name=None)
        df = pd.concat(sheets.values(), ignore_index=True)
    df.columns = [c.strip().replace(" ", "") for c in df.columns]
    df = df.rename(columns={"CustomerID": "Customer ID"}) if "CustomerID" in df.columns else df
    return clean(df)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns={"Customer ID": "CustomerID"})
    df = df.dropna(subset=["CustomerID"])
    df = df[~df["Invoice"].astype(str).str.startswith("C")]          # cancellations
    df = df[(df["Quantity"] > 0) & (df["Price"] > 0)]
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["CustomerID"] = df["CustomerID"].astype(int)
    df["LineTotal"] = df["Quantity"] * df["Price"]
    return df.drop_duplicates()
