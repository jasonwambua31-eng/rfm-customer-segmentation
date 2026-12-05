# src/config.py
from pathlib import Path

# 1. Define Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

# 2. Define File Names (The Data Contract)
RAW_DATA_FILE = RAW_DATA_DIR / "online_retail.csv" 
CLEANED_DATA_FILE = PROCESSED_DATA_DIR / "cleaned_transactions.csv"
FINAL_RFM_OUTPUT = PROCESSED_DATA_DIR / "rfm_segments.csv"

# 3. Expected raw columns (Updated to match the actual UCI dataset)
EXPECTED_COLUMNS = [
    "Invoice", "StockCode", "Description", "Quantity", 
    "InvoiceDate", "Price", "Customer ID", "Country"
]

# 4. Business Rules for Cleaning
RULES = {
    "drop_na_customer_id": True,
    "drop_cancelled_invoices": True,
    "drop_negative_quantity": True,
    "drop_negative_price": True
}

# 5. Final Output Schema (Exact order and names from Pamain's CSV)
OUTPUT_COLUMNS = [
    "Customer ID", "Recency", "Frequency", "Monetary", 
    "R_Score", "F_Score", "M_Score", "RFM_Score", "RFM_Sum", "Segment"
]