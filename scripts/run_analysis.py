# scripts/run_analysis.py - ADD VISUALIZATION
"""
run_analysis.py
Main script to run the complete pricing analysis
"""
import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from load_data import load_all_data
from data_cleaner import (clean_pricing_data, clean_competitor_data,
                         clean_sales_data, clean_inventory_data,
                         clean_returns_data, clean_ads_data, merge_all_data)
from pricing_engine import PricingEngine
from visualization import create_visualizations  # ADD THIS LINE

def main():
    print("🚀 Starting Simplified Pricing Analysis")
    print("="*60)
    
    # Create logs directory
    os.makedirs('outputs/logs', exist_ok=True)
    os.makedirs('outputs/charts', exist_ok=True)
    
    # Setup logging
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    log_file = f'outputs/logs/analysis_{timestamp}.log'
    
    def log_message(msg):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        formatted = f"[{timestamp}] {msg}"
        print(formatted)
        with open(log_file, 'a') as f:
            f.write(formatted + '\n')
    
    log_message("Starting pricing analysis")
    
    try:
        # Step 1: Load data
        log_message("Step 1: Loading data...")
        data = load_all_data()
        
        if data is None:
            log_message("Failed to load data")
            return
        
        pricing, competitor, sales, inventory, ads, returns = data
        
        # Step 2: Clean data
        log_message("Step 2: Cleaning data...")
        pricing_clean = clean_pricing_data(pricing)
        competitor_clean = clean_competitor_data(competitor)
        sales_clean = clean_sales_data(sales)
        inventory_clean = clean_inventory_data(inventory)
        returns_clean = clean_returns_data(returns)
        ads_clean = clean_ads_data(ads)
        
        # Check if cleaning was successful
        if pricing_clean.empty:
            log_message("Pricing data cleaning failed")
            return
        
        # Step 3: Merge data
        log_message("Step 3: Merging data...")
        merged_data = merge_all_data(pricing_clean, competitor_clean, sales_clean,
                                    inventory_clean, ads_clean, returns_clean)
        
        if merged_data is None or merged_data.empty:
            log_message("Data merging failed")
            return
        
        log_message(f"Merged data shape: {merged_data.shape}")
        
        # Step 4: Generate pricing recommendations
        log_message("Step 4: Generating pricing recommendations...")
        pricing_engine = PricingEngine(merged_data)
        recommendations = pricing_engine.generate_recommendations()
        
        if recommendations.empty:
            log_message("Failed to generate recommendations")
            return
        
        # Step 5: Create visualizations
        log_message("Step 5: Creating visualizations...")
        try:
            # Create charts directory
            os.makedirs('outputs/charts', exist_ok=True)
            
            # Call visualization functions
            create_visualizations(recommendations, 'outputs/charts/')
            log_message("Visualizations created successfully")
        except Exception as e:
            log_message(f"Visualization error (continuing anyway): {e}")
        
        # Step 6: Export results
        log_message("Step 6: Exporting results...")
        
        # Export to CSV
        recommendations_file = 'outputs/recommended_prices.csv'
        export_df = pricing_engine.export_recommendations(recommendations_file)
        
        if export_df is not None:
            log_message(f"Recommendations saved to: {recommendations_file}")
            
            # Create summary Excel file
            summary_file = 'outputs/pricing_summary.xlsx'
            with pd.ExcelWriter(summary_file, engine='openpyxl') as writer:
                export_df.to_excel(writer, sheet_name='All_Recommendations', index=False)
                
                # Add summary sheet
                summary = pd.DataFrame({
                    'Metric': ['Total SKUs', 'Average Price Change', 'SKUs to Increase',
                              'SKUs to Decrease', 'SKUs to Maintain', 'Analysis Date'],
                    'Value': [
                        len(export_df),
                        f"{export_df['Price_Change_%'].mean():.2f}%",
                        len(export_df[export_df['Action'] == 'Increase']),
                        len(export_df[export_df['Action'] == 'Decrease']),
                        len(export_df[export_df['Action'] == 'Maintain']),
                        datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    ]
                })
                summary.to_excel(writer, sheet_name='Summary', index=False)
            
            log_message(f"Summary saved to: {summary_file}")
            
            # Display top recommendations
            print("\n" + "="*60)
            print("TOP RECOMMENDATIONS")
            print("="*60)
            
            print("\n🏆 TOP 5 PRICE INCREASES:")
            top_increases = export_df[export_df['Action'] == 'Increase'].nlargest(5, 'Price_Change_%')
            for _, row in top_increases.iterrows():
                print(f"  {row['SKU']}: ${row['Current_Price']:.2f} → ${row['Recommended_Price']:.2f} ({row['Price_Change_%']:.1f}%)")
                print(f"     Reason: {row['Reason']}")
            
            print("\n📉 TOP 5 PRICE DECREASES:")
            top_decreases = export_df[export_df['Action'] == 'Decrease'].nsmallest(5, 'Price_Change_%')
            if not top_decreases.empty:
                for _, row in top_decreases.iterrows():
                    print(f"  {row['SKU']}: ${row['Current_Price']:.2f} → ${row['Recommended_Price']:.2f} ({row['Price_Change_%']:.1f}%)")
                    print(f"     Reason: {row['Reason']}")
            else:
                print("  No significant price decreases recommended")
            
            print("\n" + "="*60)
            print("ANALYSIS COMPLETE! ✅")
            print("="*60)
            print("\n📁 Check the 'outputs/' folder for:")
            print(f"  1. {recommendations_file} - Price recommendations")
            print(f"  2. {summary_file} - Detailed analysis")
            print(f"  3. outputs/charts/ - Visualization charts")
            print(f"  4. outputs/logs/ - Analysis logs")
            
            log_message("Analysis completed successfully")
            
        else:
            log_message("Failed to export recommendations")
            
    except Exception as e:
        error_msg = f"Error during analysis: {e}"
        print(f"\n❌ {error_msg}")
        if 'log_message' in locals():
            log_message(error_msg)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()