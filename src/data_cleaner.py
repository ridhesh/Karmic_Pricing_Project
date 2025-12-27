# src/data_cleaner.py - UPDATED VERSION
"""
data_cleaner.py
Clean and preprocess the data
"""
import pandas as pd
import numpy as np

def clean_pricing_data(df):
    """
    Clean pricing data - remove $ and % signs, convert to numeric
    """
    if df is None or df.empty:
        return pd.DataFrame()
    
    df_clean = df.copy()
    
    # Remove $ and % signs and convert to float
    currency_columns = ['FBA Fee', 'Storage Fee', 'Handling_Cost', 'Cost', 'Current_Price']
    percent_columns = ['Minimum_Acceptable_Margin_%', 'Target_Gross_Margin_%']
    
    for col in currency_columns:
        if col in df_clean.columns and df_clean[col].dtype == 'object':
            # Handle empty strings and convert
            df_clean[col] = df_clean[col].astype(str).str.replace('$', '', regex=False)
            df_clean[col] = df_clean[col].str.replace(',', '', regex=False)
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
    
    for col in percent_columns:
        if col in df_clean.columns and df_clean[col].dtype == 'object':
            df_clean[col] = df_clean[col].astype(str).str.replace('%', '', regex=False)
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(20) / 100
    
    # Calculate total cost
    cost_components = [col for col in ['Cost', 'FBA Fee', 'Storage Fee', 'Handling_Cost'] if col in df_clean.columns]
    df_clean['Total_Cost'] = df_clean[cost_components].sum(axis=1)
    
    # Calculate current margin
    df_clean['Current_Margin_%'] = 0
    mask = df_clean['Current_Price'] > 0
    df_clean.loc[mask, 'Current_Margin_%'] = (
        (df_clean.loc[mask, 'Current_Price'] - df_clean.loc[mask, 'Total_Cost']) / 
        df_clean.loc[mask, 'Current_Price']
    )
    
    return df_clean

def clean_competitor_data(df):
    """
    Clean competitor data
    """
    if df is None or df.empty:
        return pd.DataFrame()
    
    df_clean = df.copy()
    
    # Clean price columns
    price_cols = ['Avg_Competitor_Price', 'Lowest_Competitor_Price', 'Highest_Competitor_Price']
    
    for col in price_cols:
        if col in df_clean.columns and df_clean[col].dtype == 'object':
            df_clean[col] = df_clean[col].astype(str).str.replace('$', '', regex=False)
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
    
    return df_clean

def clean_sales_data(df):
    """
    Clean historical sales data
    """
    if df is None or df.empty:
        return pd.DataFrame()
    
    df_clean = df.copy()
    
    # Convert numeric columns
    numeric_cols = ['Sessions - Total', 'Page Views - Total', 'Units Ordered', 'Ordered Product Sales']
    
    for col in numeric_cols:
        if col in df_clean.columns:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
    
    # Calculate conversion rate
    if 'Sessions - Total' in df_clean.columns and 'Units Ordered' in df_clean.columns:
        df_clean['Conversion_Rate_%'] = 0
        mask = df_clean['Sessions - Total'] > 0
        df_clean.loc[mask, 'Conversion_Rate_%'] = (
            df_clean.loc[mask, 'Units Ordered'] / df_clean.loc[mask, 'Sessions - Total'] * 100
        )
    
    # Calculate average order value
    if 'Ordered Product Sales' in df_clean.columns and 'Units Ordered' in df_clean.columns:
        df_clean['Avg_Order_Value'] = 0
        mask = df_clean['Units Ordered'] > 0
        df_clean.loc[mask, 'Avg_Order_Value'] = (
            df_clean.loc[mask, 'Ordered Product Sales'] / df_clean.loc[mask, 'Units Ordered']
        )
    
    return df_clean

def clean_inventory_data(df):
    """
    Clean inventory health data
    """
    if df is None or df.empty:
        return pd.DataFrame()
    
    df_clean = df.copy()
    
    # Convert numeric columns
    numeric_cols = ['total-inventory', 'available', 'inbound-shipped', 'inbound-received',
                   'reserved-quantity', 'unfulfillable-quantity', 'sell-through',
                   'days-of-supply', 'weeks-of-cover-t30', 'weeks-of-cover-t90']
    
    for col in numeric_cols:
        if col in df_clean.columns:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
    
    # Calculate inventory health score
    if 'days-of-supply' in df_clean.columns:
        conditions = [
            df_clean['days-of-supply'] < 30,
            df_clean['days-of-supply'].between(30, 90),
            df_clean['days-of-supply'] > 90
        ]
        choices = ['Low', 'Optimal', 'High']
        df_clean['Inventory_Level'] = np.select(conditions, choices, default='Unknown')
    
    return df_clean

def clean_ads_data(df):
    """
    Clean ads performance data
    """
    if df is None or df.empty:
        return pd.DataFrame()
    
    df_clean = df.copy()
    
    # Convert date if exists
    if 'date' in df_clean.columns:
        df_clean['date'] = pd.to_datetime(df_clean['date'], errors='coerce')
    
    # Convert numeric columns
    numeric_cols = ['impressions', 'clicks', 'costPerClick', 'cost', 'spend',
                   'purchases7d', 'sales7d', 'acosClicks7d', 'roasClicks7d',
                   'clickThroughRate']
    
    for col in numeric_cols:
        if col in df_clean.columns:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
    
    # Ensure clickThroughRate exists
    if 'clickThroughRate' not in df_clean.columns and 'impressions' in df_clean.columns and 'clicks' in df_clean.columns:
        df_clean['clickThroughRate'] = 0
        mask = df_clean['impressions'] > 0
        df_clean.loc[mask, 'clickThroughRate'] = (
            df_clean.loc[mask, 'clicks'] / df_clean.loc[mask, 'impressions'] * 100
        )
    
    return df_clean

def clean_returns_data(df):
    """
    Clean returns data
    """
    if df is None or df.empty:
        return pd.DataFrame()
    
    df_clean = df.copy()
    
    # Clean column names (remove newlines)
    df_clean.columns = [col.replace('\n', ' ').strip() for col in df_clean.columns]
    
    # Convert return quantities to numeric
    return_cols = ['Return Quantity (Last 7 days)', 'Return Quantity (Last 30 days)',
                  'Return Quantity (Last 60 days)', 'Return Quantity (Last 90 days)']
    
    for col in return_cols:
        if col in df_clean.columns:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
    
    return df_clean

def merge_all_data(pricing, competitor, sales, inventory, ads, returns):
    """
    Merge all datasets on SKU
    """
    # Check if any dataset is empty
    if pricing is None or pricing.empty:
        print("❌ Pricing data is empty or None")
        return None
    
    print("  • Aggregating sales data...")
    # Group sales data by SKU
    sales_agg = sales.groupby('SKU').agg({
        'Sessions - Total': 'sum',
        'Units Ordered': 'sum',
        'Ordered Product Sales': 'sum',
        'Conversion_Rate_%': 'mean'
    }).reset_index()
    
    print("  • Aggregating ads data...")
    # Group ads data by SKU
    ads_agg_columns = {
        'impressions': 'sum',
        'clicks': 'sum',
        'cost': 'sum',
        'sales7d': 'sum',
    }
    
    # Add optional columns if they exist
    if 'roasClicks7d' in ads.columns:
        ads_agg_columns['roasClicks7d'] = 'mean'
    if 'clickThroughRate' in ads.columns:
        ads_agg_columns['clickThroughRate'] = 'mean'
    
    ads_agg = ads.groupby('SKU').agg(ads_agg_columns).reset_index()
    
    print("  • Merging all datasets...")
    # Start with pricing data as base
    merged = pricing.copy()
    
    # Merge competitor data
    if not competitor.empty:
        merged = pd.merge(merged, competitor, on='SKU', how='left', suffixes=('', '_comp'))
    
    # Merge sales data
    if not sales_agg.empty:
        merged = pd.merge(merged, sales_agg, on='SKU', how='left', suffixes=('', '_sales'))
    
    # Merge inventory data
    inventory_cols = ['SKU', 'available', 'days-of-supply', 'sell-through']
    if 'Inventory_Level' in inventory.columns:
        inventory_cols.append('Inventory_Level')
    
    if not inventory.empty:
        merged = pd.merge(merged, inventory[inventory_cols], on='SKU', how='left', suffixes=('', '_inv'))
    
    # Merge ads data
    if not ads_agg.empty:
        merged = pd.merge(merged, ads_agg, on='SKU', how='left', suffixes=('', '_ads'))
    
    # Merge returns data
    if not returns.empty:
        # Clean returns column names before merging
        returns.columns = [col.replace('\n', ' ').strip() for col in returns.columns]
        merged = pd.merge(merged, returns, on='SKU', how='left', suffixes=('', '_returns'))
    
    # Fill missing values
    numeric_cols = merged.select_dtypes(include=[np.number]).columns
    merged[numeric_cols] = merged[numeric_cols].fillna(0)
    
    # Calculate return rate
    returns_30d_col = 'Return Quantity (Last 30 days)'
    if returns_30d_col in merged.columns:
        merged['Return_Rate_%'] = 0
        mask = merged['Units Ordered'] > 0
        merged.loc[mask, 'Return_Rate_%'] = (
            merged.loc[mask, returns_30d_col] / merged.loc[mask, 'Units Ordered'] * 100
        )
    else:
        merged['Return_Rate_%'] = 0
    
    print(f"✅ Merged dataset created with {merged.shape[0]} SKUs and {merged.shape[1]} columns")
    
    return merged