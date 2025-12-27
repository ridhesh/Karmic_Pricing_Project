"""
load_data.py
Load and inspect all JSON data files
"""
import pandas as pd
import numpy as np
import json

def load_all_data():
    """
    Load all JSON files and return DataFrames
    """
    try:
        # Load pricing data
        pricing_df = pd.read_json('data/pricing_data.json')
        
        # Load competitor data
        competitor_df = pd.read_json('data/competitor_data.json')
        
        # Load historical sales data
        sales_df = pd.read_json('data/historical_sales.json')
        
        # Load inventory health data
        inventory_df = pd.read_json('data/inventory_health.json')
        
        # Load ads performance data
        ads_df = pd.read_json('data/ads_performance.json')
        
        # Load returns data
        returns_df = pd.read_json('data/returns_data.json')
        
        print("✅ All files loaded successfully!")
        print(f"Pricing data: {pricing_df.shape[0]} SKUs")
        print(f"Competitor data: {competitor_df.shape[0]} SKUs")
        print(f"Sales data: {sales_df.shape[0]} records")
        print(f"Inventory data: {inventory_df.shape[0]} SKUs")
        print(f"Ads data: {ads_df.shape[0]} records")
        print(f"Returns data: {returns_df.shape[0]} SKUs")
        
        return pricing_df, competitor_df, sales_df, inventory_df, ads_df, returns_df
        
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print("Please make sure all JSON files are in the 'data' folder")
        return None

def inspect_data(df, name):
    """
    Print basic info about a DataFrame
    """
    print(f"\n{'='*50}")
    print(f"📊 {name} - Basic Information")
    print(f"{'='*50}")
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print("\nFirst 3 rows:")
    print(df.head(3))
    print("\nData types:")
    print(df.dtypes)
    print("\nMissing values:")
    print(df.isnull().sum())
    
if __name__ == "__main__":
    # Load all data
    data = load_all_data()
    
    if data:
        pricing, competitor, sales, inventory, ads, returns = data
        
        # Inspect each dataset
        inspect_data(pricing, "Pricing Data")
        inspect_data(competitor, "Competitor Data")
        inspect_data(sales, "Sales Data")
        inspect_data(inventory, "Inventory Data")
        inspect_data(ads, "Ads Data")
        inspect_data(returns, "Returns Data")