"""
analysis_tools.py
Additional analysis functions and utilities
"""
import pandas as pd
import numpy as np
from scipy import stats

def calculate_price_elasticity(df, price_col='Current_Price', quantity_col='Units Ordered'):
    """
    Estimate price elasticity for products
    """
    # Simple elasticity calculation
    df_elasticity = df.copy()
    
    # Group by price ranges if needed
    df_elasticity['Price_Range'] = pd.qcut(df_elasticity[price_col], q=4, labels=['Low', 'Medium-Low', 'Medium-High', 'High'])
    
    elasticity_results = []
    
    for sku in df_elasticity['SKU'].unique():
        sku_data = df_elasticity[df_elasticity['SKU'] == sku]
        
        if len(sku_data) > 1:
            # Simple correlation between price and quantity
            correlation = sku_data[price_col].corr(sku_data[quantity_col])
            
            # Percentage changes
            price_changes = sku_data[price_col].pct_change().dropna()
            quantity_changes = sku_data[quantity_col].pct_change().dropna()
            
            if len(price_changes) > 0 and len(quantity_changes) > 0:
                # Elasticity = % change in quantity / % change in price
                elasticity = (quantity_changes.mean() / price_changes.mean()) if price_changes.mean() != 0 else 0
                
                elasticity_results.append({
                    'SKU': sku,
                    'Price_Elasticity': elasticity,
                    'Correlation': correlation,
                    'Interpretation': 'Elastic' if abs(elasticity) > 1 else 'Inelastic'
                })
    
    return pd.DataFrame(elasticity_results)

def segment_products(df):
    """
    Segment products based on multiple dimensions
    """
    segments = []
    
    for _, row in df.iterrows():
        # Segment based on margin
        if row['Current_Margin_%'] > row['Target_Gross_Margin_%']:
            margin_segment = 'High Margin'
        elif row['Current_Margin_%'] > row['Minimum_Acceptable_Margin_%']:
            margin_segment = 'Target Margin'
        else:
            margin_segment = 'Low Margin'
        
        # Segment based on inventory
        if 'days-of-supply' in row:
            if row['days-of-supply'] < 30:
                inventory_segment = 'Low Stock'
            elif row['days-of-supply'] > 90:
                inventory_segment = 'High Stock'
            else:
                inventory_segment = 'Optimal Stock'
        else:
            inventory_segment = 'Unknown'
        
        # Segment based on demand
        if 'Conversion_Rate_%' in row:
            if row['Conversion_Rate_%'] > 10:
                demand_segment = 'High Demand'
            elif row['Conversion_Rate_%'] > 5:
                demand_segment = 'Medium Demand'
            else:
                demand_segment = 'Low Demand'
        else:
            demand_segment = 'Unknown'
        
        # Strategic segment
        if row['Product Role'] == 'Seasonal':
            strategic_segment = 'Seasonal'
        elif 'Core' in str(row['Product Role']):
            strategic_segment = 'Core'
        else:
            strategic_segment = 'Other'
        
        segments.append({
            'SKU': row['SKU'],
            'Margin_Segment': margin_segment,
            'Inventory_Segment': inventory_segment,
            'Demand_Segment': demand_segment,
            'Strategic_Segment': strategic_segment,
            'Combined_Segment': f"{strategic_segment} - {margin_segment} - {demand_segment}"
        })
    
    return pd.DataFrame(segments)

def optimize_pricing_by_segment(df, segments_df):
    """
    Apply different pricing strategies by segment
    """
    merged = pd.merge(df, segments_df, on='SKU', how='left')
    
    # Define segment-specific pricing rules
    def apply_segment_pricing(row):
        segment = row['Combined_Segment']
        
        if 'Core - High Margin - High Demand' in segment:
            # Premium products - can increase price
            return 1.15
        elif 'Core - Low Margin - High Demand' in segment:
            # Increase price to reach target margin
            return 1.10
        elif 'Seasonal - High Stock' in segment:
            # Clearance pricing for seasonal items
            return 0.85
        elif 'Low Stock' in segment and 'High Demand' in segment:
            # High demand, low stock - premium pricing
            return 1.20
        elif 'High Stock' in segment and 'Low Demand' in segment:
            # Clearance pricing
            return 0.80
        else:
            # Default adjustment
            return 1.00
    
    merged['Segment_Adjustment'] = merged.apply(apply_segment_pricing, axis=1)
    merged['Segment_Adjusted_Price'] = merged['Current_Price'] * merged['Segment_Adjustment']
    
    return merged

def calculate_projected_impact(df, price_col='Recommended_Price'):
    """
    Project the business impact of price changes
    """
    results = []
    
    for _, row in df.iterrows():
        current_price = row['Current_Price']
        new_price = row[price_col]
        
        # Estimate quantity change based on price elasticity (simplified)
        price_change_pct = (new_price - current_price) / current_price
        
        # Assume elasticity of -0.5 (for every 1% price increase, 0.5% decrease in quantity)
        elasticity = -0.5
        quantity_change_pct = price_change_pct * elasticity
        
        current_quantity = row.get('Units Ordered', 100)  # Default if not available
        new_quantity = current_quantity * (1 + quantity_change_pct)
        
        current_revenue = current_price * current_quantity
        new_revenue = new_price * new_quantity
        
        current_profit = (current_price - row['Total_Cost']) * current_quantity
        new_profit = (new_price - row['Total_Cost']) * new_quantity
        
        results.append({
            'SKU': row['SKU'],
            'Current_Price': current_price,
            'New_Price': new_price,
            'Price_Change_%': price_change_pct * 100,
            'Current_Quantity': current_quantity,
            'Projected_Quantity': new_quantity,
            'Quantity_Change_%': quantity_change_pct * 100,
            'Current_Revenue': current_revenue,
            'Projected_Revenue': new_revenue,
            'Revenue_Change_%': ((new_revenue - current_revenue) / current_revenue) * 100,
            'Current_Profit': current_profit,
            'Projected_Profit': new_profit,
            'Profit_Change_%': ((new_profit - current_profit) / current_profit) * 100 if current_profit != 0 else 0
        })
    
    return pd.DataFrame(results)

def generate_insights_report(df):
    """
    Generate key insights from the data
    """
    insights = []
    
    # Insight 1: High return items
    if 'Return_Rate_%' in df.columns:
        high_return = df[df['Return_Rate_%'] > 15]
        if len(high_return) > 0:
            insights.append({
                'Insight': 'High Return Items',
                'Description': f"{len(high_return)} SKUs have return rates >15%",
                'Recommendation': 'Review product quality, consider price reductions',
                'Example_SKUs': ', '.join(high_return['SKU'].head(3).tolist())
            })
    
    # Insight 2: Out of stock items
    if 'available' in df.columns:
        oos = df[df['available'] == 0]
        if len(oos) > 0:
            insights.append({
                'Insight': 'Out of Stock Items',
                'Description': f"{len(oos)} SKUs are currently out of stock",
                'Recommendation': 'Increase prices for high-demand OOS items',
                'Example_SKUs': ', '.join(oos['SKU'].head(3).tolist())
            })
    
    # Insight 3: Pricing vs Competitors
    if 'Avg_Competitor_Price' in df.columns:
        underpriced = df[df['Current_Price'] < df['Avg_Competitor_Price'] * 0.9]
        if len(underpriced) > 0:
            avg_underpricing = ((underpriced['Avg_Competitor_Price'] - underpriced['Current_Price']) / underpriced['Avg_Competitor_Price']).mean() * 100
            insights.append({
                'Insight': 'Underpriced vs Competitors',
                'Description': f"{len(underpriced)} SKUs are >10% below competitor average",
                'Recommendation': 'Gradually increase prices toward market average',
                'Example_SKUs': ', '.join(underpriced['SKU'].head(3).tolist())
            })
    
    # Insight 4: High performing ads
    if 'roasClicks7d' in df.columns:
        high_roas = df[df['roasClicks7d'] > 3]
        if len(high_roas) > 0:
            insights.append({
                'Insight': 'High ROAS Products',
                'Description': f"{len(high_roas)} SKUs have ROAS > 3 (strong ad performance)",
                'Recommendation': 'Increase ad spend, consider slight price increases',
                'Example_SKUs': ', '.join(high_roas['SKU'].head(3).tolist())
            })
    
    return pd.DataFrame(insights)