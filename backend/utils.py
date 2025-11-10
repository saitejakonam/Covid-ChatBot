import pandas as pd
import os

def load_faq_data(filepath):
    if not os.path.exists(filepath):
        print(f"🚨 Error: The file {filepath} does not exist!")
        return pd.DataFrame()  # Return empty DataFrame to avoid crashes
    
    try:
        df = pd.read_csv(filepath)
        print(f"✅ Loaded {len(df)} rows from {filepath}")
        return df.dropna().reset_index(drop=True)
    except Exception as e:
        print(f"🚨 Error reading {filepath}: {e}")
        return pd.DataFrame()