# test_visualization.py
"""
Test script to generate charts
"""
import pandas as pd
from src.visualization import create_visualizations

# Load your data
df = pd.read_csv('outputs/recommended_prices.csv')

# Generate charts
print("Testing visualization module...")
success = create_visualizations(df, 'outputs/charts/')

if success:
    print("\n✅ Charts generated successfully!")
    print("Check the outputs/charts/ folder for:")
    print("  - price_change_distribution.png")
    print("  - action_breakdown.png")
    print("  - top_increases.png")
    print("  - margin_vs_price_change.png")
    print("  - inventory_vs_price_change.png")
    print("  - competitor_comparison.png")
else:
    print("\n❌ Failed to generate charts")