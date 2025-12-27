# scripts/create_dashboard.py
"""
Create a pricing dashboard Excel file
"""
import pandas as pd
import numpy as np
from datetime import datetime
import os

def create_pricing_dashboard():
    """Create an Excel dashboard with multiple sheets"""
    
    print("📊 Creating Pricing Dashboard...")
    
    # Load recommendations
    try:
        df = pd.read_csv('outputs/recommended_prices.csv')
        print(f"  ✓ Loaded {len(df)} recommendations")
    except FileNotFoundError:
        print("❌ Recommendations file not found")
        return
    
    # Create dashboard file
    dashboard_file = 'outputs/pricing_dashboard.xlsx'
    
    with pd.ExcelWriter(dashboard_file, engine='openpyxl') as writer:
        # Sheet 1: All Recommendations
        df.to_excel(writer, sheet_name='All_Recommendations', index=False)
        
        # Sheet 2: Summary
        summary_data = {
            'Metric': ['Total SKUs', 'SKUs to Increase', 'SKUs to Decrease', 
                      'SKUs to Maintain', 'Average Price Change', 
                      'Maximum Increase', 'Minimum Increase'],
            'Value': [
                len(df),
                len(df[df['Action'] == 'Increase']),
                len(df[df['Action'] == 'Decrease']),
                len(df[df['Action'] == 'Maintain']),
                f"{df['Price_Change_%'].mean():.1f}%",
                f"{df['Price_Change_%'].max():.1f}%",
                f"{df[df['Price_Change_%'] > 0]['Price_Change_%'].min():.1f}%" if len(df[df['Price_Change_%'] > 0]) > 0 else "0%"
            ]
        }
        pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
        
        # Sheet 3: Top Increases
        top_increases = df[df['Action'] == 'Increase'].nlargest(20, 'Price_Change_%')
        top_increases.to_excel(writer, sheet_name='Top_Increases', index=False)
        
        # Sheet 4: By Product Role
        if 'Product Role' in df.columns:
            role_summary = df.groupby('Product Role').agg({
                'SKU': 'count',
                'Price_Change_%': 'mean',
                'Current_Price': 'mean',
                'Recommended_Price': 'mean'
            }).round(2)
            role_summary.columns = ['Count', 'Avg_Change_%', 'Avg_Current_Price', 'Avg_Recommended_Price']
            role_summary.to_excel(writer, sheet_name='By_Product_Role')
        
        # Sheet 5: Implementation Priority
        priority_df = df.copy()
        
        # Add priority score
        def calculate_priority(row):
            score = 0
            if row['Action'] == 'Increase':
                score += 10
            score += abs(row['Price_Change_%']) / 10  # Larger changes get higher priority
            if 'days-of-supply' in row and row['days-of-supply'] < 30:
                score += 5  # Low inventory gets priority
            if 'Return_Rate_%' in row and row['Return_Rate_%'] < 5:
                score += 3  # Low returns get priority
            return score
        
        if 'days-of-supply' in df.columns and 'Return_Rate_%' in df.columns:
            priority_df['Priority_Score'] = priority_df.apply(calculate_priority, axis=1)
            priority_df = priority_df.sort_values('Priority_Score', ascending=False)
            priority_df[['SKU', 'Product_description', 'Action', 'Price_Change_%', 
                        'Priority_Score', 'days-of-supply', 'Return_Rate_%']].to_excel(
                writer, sheet_name='Implementation_Priority', index=False)
        
        # Sheet 6: Quick Wins (high impact, easy implementation)
        quick_wins = df[
            (df['Action'] == 'Increase') & 
            (df['Price_Change_%'] > 5) & 
            (df['Price_Change_%'] < 20)  # Not too drastic
        ].sort_values('Price_Change_%', ascending=False)
        
        if not quick_wins.empty:
            quick_wins.to_excel(writer, sheet_name='Quick_Wins', index=False)
        
        # Sheet 7: Monitoring Checklist
        checklist_data = {
            'Week': ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Month 2', 'Month 3'],
            'Action': [
                'Implement top 5 price increases',
                'Monitor sales velocity, implement next 5',
                'Review competitor reactions, implement next 5',
                'Complete all price increases, analyze impact',
                'Full impact assessment, adjust as needed',
                'Quarterly pricing review, update strategy'
            ],
            'Metrics to Track': [
                'Sales volume, conversion rates',
                'Competitor prices, inventory levels',
                'Customer feedback, return rates',
                'Revenue impact, margin improvement',
                'Long-term sales trends, market position',
                'Annual performance, strategy refinement'
            ]
        }
        pd.DataFrame(checklist_data).to_excel(writer, sheet_name='Implementation_Checklist', index=False)
    
    print(f"✅ Dashboard created: {dashboard_file}")
    print("   Contains 7 sheets with comprehensive analysis")
    
    return dashboard_file

if __name__ == "__main__":
    create_pricing_dashboard()