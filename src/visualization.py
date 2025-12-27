# src/visualization.py - SIMPLIFIED WORKING VERSION
"""
visualization.py
Create charts and visualizations
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os

def set_visualization_style():
    """Set consistent visualization style"""
    plt.style.use('seaborn-v0_8-whitegrid')
    sns.set_palette("husl")
    plt.rcParams['figure.figsize'] = (12, 8)
    plt.rcParams['font.size'] = 12

def create_visualizations(df, output_dir='outputs/charts/'):
    """
    Create all visualizations for the pricing analysis
    """
    print("📊 Creating visualizations...")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Chart 1: Price change distribution
    plt.figure(figsize=(10, 6))
    plt.hist(df['Price_Change_%'], bins=20, edgecolor='black', alpha=0.7, color='skyblue')
    plt.axvline(x=0, color='red', linestyle='--', linewidth=2, label='No Change')
    plt.axvline(x=df['Price_Change_%'].mean(), color='green', linestyle='-', 
                linewidth=2, label=f'Mean: {df["Price_Change_%"].mean():.1f}%')
    plt.xlabel('Price Change (%)')
    plt.ylabel('Number of SKUs')
    plt.title('Distribution of Recommended Price Changes')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'{output_dir}price_change_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Created: {output_dir}price_change_distribution.png")
    
    # Chart 2: Action breakdown
    plt.figure(figsize=(8, 8))
    action_counts = df['Action'].value_counts()
    colors = ['#4CAF50' if x == 'Increase' else '#F44336' if x == 'Decrease' else '#2196F3' for x in action_counts.index]
    plt.pie(action_counts.values, labels=action_counts.index, autopct='%1.1f%%',
            colors=colors, startangle=90)
    plt.title('Price Action Recommendations')
    plt.tight_layout()
    plt.savefig(f'{output_dir}action_breakdown.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Created: {output_dir}action_breakdown.png")
    
    # Chart 3: Top 10 price increases
    if len(df[df['Action'] == 'Increase']) > 0:
        top_increases = df[df['Action'] == 'Increase'].nlargest(10, 'Price_Change_%')
        plt.figure(figsize=(12, 8))
        bars = plt.barh(range(len(top_increases)), top_increases['Price_Change_%'], 
                       color='green', alpha=0.7)
        plt.yticks(range(len(top_increases)), top_increases['SKU'])
        plt.xlabel('Price Increase (%)')
        plt.title('Top 10 SKUs - Recommended Price Increases')
        plt.gca().invert_yaxis()
        
        # Add value labels
        for i, (bar, value) in enumerate(zip(bars, top_increases['Price_Change_%'])):
            plt.text(value + 0.5, bar.get_y() + bar.get_height()/2,
                    f'{value:.1f}%', va='center')
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}top_increases.png', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Created: {output_dir}top_increases.png")
    
    # Chart 4: Margin vs Price Change
    if 'Current_Margin_%' in df.columns:
        plt.figure(figsize=(10, 6))
        scatter = plt.scatter(df['Current_Margin_%'] * 100, df['Price_Change_%'],
                            c=df['Target_Gross_Margin_%'] * 100, cmap='RdYlGn',
                            alpha=0.6, s=100)
        plt.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        plt.xlabel('Current Margin (%)')
        plt.ylabel('Price Change (%)')
        plt.title('Current Margin vs Recommended Price Change')
        plt.colorbar(scatter, label='Target Margin (%)')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{output_dir}margin_vs_price_change.png', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Created: {output_dir}margin_vs_price_change.png")
    
    # Chart 5: Inventory vs Price Change
    if 'days-of-supply' in df.columns:
        plt.figure(figsize=(10, 6))
        scatter = plt.scatter(df['days-of-supply'], df['Price_Change_%'],
                            c=df['sell-through'], cmap='viridis',
                            alpha=0.6, s=100)
        plt.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        plt.axvline(x=30, color='orange', linestyle=':', alpha=0.5, label='30 Days (Low)')
        plt.axvline(x=90, color='red', linestyle=':', alpha=0.5, label='90 Days (High)')
        plt.xlabel('Days of Supply')
        plt.ylabel('Price Change (%)')
        plt.title('Inventory Health vs Recommended Price Change')
        plt.colorbar(scatter, label='Sell-through Rate')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{output_dir}inventory_vs_price_change.png', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Created: {output_dir}inventory_vs_price_change.png")
    
    # Chart 6: Competitor Price Comparison
    if 'Avg_Competitor_Price' in df.columns:
        plt.figure(figsize=(10, 6))
        plt.scatter(df['Avg_Competitor_Price'], df['Current_Price'], 
                   alpha=0.6, s=100, label='Current Price')
        plt.scatter(df['Avg_Competitor_Price'], df['Recommended_Price'], 
                   alpha=0.6, s=100, label='Recommended Price', marker='^')
        
        # Add diagonal line for reference
        min_val = min(df['Avg_Competitor_Price'].min(), df['Current_Price'].min(), df['Recommended_Price'].min())
        max_val = max(df['Avg_Competitor_Price'].max(), df['Current_Price'].max(), df['Recommended_Price'].max())
        plt.plot([min_val, max_val], [min_val, max_val], 'r--', alpha=0.5, label='Price Parity')
        
        plt.xlabel('Average Competitor Price ($)')
        plt.ylabel('Our Price ($)')
        plt.title('Price Comparison with Competitors')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{output_dir}competitor_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Created: {output_dir}competitor_comparison.png")
    
    print(f"✅ All visualizations saved to {output_dir}")
    return True

# For testing the module directly
if __name__ == "__main__":
    print("This is a module, not a standalone script.")
    print("Import it in other scripts or run:")
    print("  python scripts/run_analysis.py")
    
    # Test with sample data
    test_data = pd.DataFrame({
        'SKU': ['TEST-01', 'TEST-02', 'TEST-03'],
        'Current_Price': [10, 20, 30],
        'Recommended_Price': [12, 18, 35],
        'Price_Change_%': [20, -10, 16.7],
        'Action': ['Increase', 'Decrease', 'Increase'],
        'Current_Margin_%': [0.2, 0.3, 0.25],
        'Target_Gross_Margin_%': [0.25, 0.35, 0.3],
        'Avg_Competitor_Price': [11, 19, 32],
        'days-of-supply': [20, 100, 50],
        'sell-through': [1.5, 0.8, 1.2]
    })
    
    print("\nTest visualization with sample data...")
    create_visualizations(test_data, 'test_charts/')