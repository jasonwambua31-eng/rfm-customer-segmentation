import pandas as pd
import numpy as np
from src.config import CLEANED_DATA_FILE, FINAL_RFM_OUTPUT, OUTPUT_COLUMNS

def load_cleaned_data():
    """Load the cleaned transaction data."""
    print(f"Loading data from {CLEANED_DATA_FILE}...")
    
    # Load the CSV
    df = pd.read_csv(CLEANED_DATA_FILE)
    
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce', format='mixed')
    
    # Drop any rows where the date conversion failed (just to be safe)
    df = df.dropna(subset=['InvoiceDate'])
    
    print(f"Successfully loaded {len(df)} transactions.")
    return df

def calculate_rfm(df):
    """Calculate Recency, Frequency, and Monetary values per customer."""
    print("Calculating RFM metrics...")
    
    # Reference date is the day after the last transaction in the dataset
    reference_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)
    
    rfm = df.groupby('Customer ID').agg({
        'InvoiceDate': lambda x: (reference_date - x.max()).days, 
        'Invoice': 'nunique',  
        'Price': 'sum'          
    }).reset_index()
    
    rfm.columns = ['Customer ID', 'Recency', 'Frequency', 'Monetary']
    
    # FIX THE FLOATING POINT BUG: Round Monetary to 2 decimal places
    rfm['Monetary'] = rfm['Monetary'].round(2)
    
    return rfm

def assign_rfm_scores(rfm):
    """Assign 1-5 scores for R, F, and M using quantiles."""
    print("Assigning RFM scores (1-5)...")
    
    # We use rank(method='first') to handle ties gracefully before applying qcut
    rfm['R_Score'] = pd.qcut(rfm['Recency'].rank(method='first'), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    
    # Calculate sumnd Concatenated Score
    rfm['RFM_Sum'] = rfm['R_Score'] + rfm['F_Score'] + rfm['M_Score']
    
    rfm['RFM_Score'] = (rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)).astype(int)
    
    return rfm

def assign_segments(rfm):
    """Assign business segments based on RFM scores."""
    print("Assigning customer segments...")
    
    # Reverse-engineered logic from Pamain's CSV to match his 9 segments exactly
    conditions = [
        (rfm['R_Score'] >= 4) & (rfm['F_Score'] >= 4), # Champions
        (rfm['R_Score'] <= 2) & (rfm['F_Score'] <= 2) & (rfm['M_Score'] >= 4), # Cannot Lose Them
        (rfm['R_Score'] == 1) & (rfm['F_Score'] <= 2), # Lost
        (rfm['R_Score'] == 2) & (rfm['F_Score'] <= 2), # Hibernating
        (rfm['R_Score'] >= 4) & (rfm['F_Score'] <= 2), # New Customers
        (rfm['R_Score'] == 3) & (rfm['F_Score'] <= 2), # Promising
        (rfm['R_Score'] <= 2) & (rfm['F_Score'] == 3), # Needs Attention
        (rfm['R_Score'] <= 2) & (rfm['F_Score'] >= 4)  # At Risk
    ]
    
    choices = [
        'Champions', 'Cannot Lose Them', 'Lost', 'Hibernating',
        'New Customers', 'Promising', 'Needs Attention', 'At Risk'
    ]
    
    # Default fallback for anyone who doesn't match the above (e.g., R=3, F=3)
    rfm['Segment'] = np.select(conditions, choices, default='Loyal Customers')
    
    return rfm

def save_rfm(rfm):
    """Save to CSV matching Pamain's exact schema and column order."""
    print(f"Saving results to {FINAL_RFM_OUTPUT}...")
    
    # Ensure column order matches his CSV exactly
    rfm_final = rfm[OUTPUT_COLUMNS]
    
    rfm_final.to_csv(FINAL_RFM_OUTPUT, index=False)
    print("Transformation complete! RFM segments saved.")

if __name__ == "__main__":
    # Run the pipeline
    df = load_cleaned_data()
    rfm = calculate_rfm(df)
    rfm = assign_rfm_scores(rfm)
    rfm = assign_segments(rfm)
    save_rfm(rfm)