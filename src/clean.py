import pandas as pd
from src.config import RAW_DATA_FILE, CLEANED_DATA_FILE, RULES, EXPECTED_COLUMNS

def load_raw_data():
    """Load the raw transaction data."""
    print(f"Loading raw data from {RAW_DATA_FILE}...")
    
    if not RAW_DATA_FILE.exists():
        raise FileNotFoundError(
            f"Raw data file not found at {RAW_DATA_FILE}. "
            "Please download the 'Online Retail II' raw dataset and place it in the data/raw/ folder."
        )
    
    # We specify dtypes to prevent pandas from misinterpreting the invoice as numbers
    df = pd.read_csv(RAW_DATA_FILE, dtype={'Invoice': str, 'StockCode': str, 'Description': str})
    return df

def validate_columns(df):
    """Check if all expected columns are present."""
    missing_cols = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns: {missing_cols}")
    print("Column validation passed.")
    return df

def apply_cleaning_rules(df):
    """Apply business rules defined in config.py."""
    initial_rows = len(df)
    print(f"Starting with {initial_rows} rows...")

    # Rule 1: Drop rows with missing Customer ID (FIXED: Uses 'Customer ID' with a space)
    if RULES.get("drop_na_customer_id"):
        before = len(df)
        df = df.dropna(subset=['Customer ID'])
        print(f"-> Dropped {before - len(df)} rows with missing Customer ID.")

    # Rule 2: Drop cancelled invoices (FIXED: Uses 'Invoice' instead of 'InvoiceNo')
    if RULES.get("drop_cancelled_invoices"):
        before = len(df)
        df = df[~df['Invoice'].astype(str).str.startswith('C')]
        print(f"-> Dropped {before - len(df)} cancelled invoices.")

    # Rule 3: Drop negative quantities
    if RULES.get("drop_negative_quantity"):
        before = len(df)
        df = df[df['Quantity'] > 0]
        print(f"-> Dropped {before - len(df)} rows with negative Quantity.")

    # Rule 4: Drop negative prices
    if RULES.get("drop_negative_price"):
        before = len(df)
        df = df[df['Price'] > 0]
        print(f"-> Dropped {before - len(df)} rows with negative Price.")

    print(f"Cleaning complete. Kept {len(df)} out of {initial_rows} rows.")
    return df

def save_cleaned_data(df):
    """Save the cleaned data to a CSV file."""
    print(f"Saving cleaned data to {CLEANED_DATA_FILE}...")
    
    # Ensure the processed directory exists
    CLEANED_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    df.to_csv(CLEANED_DATA_FILE, index=False)
    print("Cleaned data saved successfully!")

if __name__ == "__main__":
    raw_df = load_raw_data()
    validated_df = validate_columns(raw_df)
    cleaned_df = apply_cleaning_rules(validated_df)
    save_cleaned_data(cleaned_df)