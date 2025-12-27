# config/settings.py
"""
Configuration settings for the pricing analysis project
"""

# Pricing Strategy Parameters
PRICING_CONFIG = {
    'minimum_margin_buffer': 0.02,  # 2% buffer above minimum acceptable margin
    'max_price_increase': 0.25,     # Maximum 25% price increase
    'max_price_decrease': 0.30,     # Maximum 30% price decrease
    
    # Factor weights for pricing algorithm
    'weights': {
        'demand': 0.25,
        'inventory': 0.25,
        'competition': 0.20,
        'returns': 0.15,
        'ads_performance': 0.10,
        'product_role': 0.05
    },
    
    # Thresholds for different factors
    'thresholds': {
        'high_conversion': 10,      # Conversion rate > 10%
        'low_conversion': 1,        # Conversion rate < 1%
        'low_inventory_days': 30,   # Days of supply < 30
        'high_inventory_days': 90,  # Days of supply > 90
        'high_return_rate': 10,     # Return rate > 10%
        'low_return_rate': 2,       # Return rate < 2%
        'good_roas': 2,             # ROAS > 2
        'excellent_roas': 5         # ROAS > 5
    },
    
    # Adjustment factors
    'adjustments': {
        'high_demand_increase': 1.10,
        'low_demand_decrease': 0.90,
        'low_inventory_increase': 1.15,
        'high_inventory_decrease': 0.85,
        'high_returns_decrease': 0.90,
        'low_returns_increase': 1.05,
        'good_roas_increase': 1.05,
        'excellent_roas_increase': 1.10
    }
}

# File paths
DATA_PATHS = {
    'pricing': 'data/pricing_data.json',
    'competitor': 'data/competitor_data.json',
    'sales': 'data/historical_sales.json',
    'inventory': 'data/inventory_health.json',
    'ads': 'data/ads_performance.json',
    'returns': 'data/returns_data.json'
}

OUTPUT_PATHS = {
    'recommendations': 'outputs/recommended_prices.csv',
    'summary': 'outputs/pricing_summary.xlsx',
    'charts': 'outputs/charts/',
    'logs': 'outputs/logs/'
}

# Analysis Settings
ANALYSIS_CONFIG = {
    'currency': 'USD',
    'date_format': '%Y-%m-%d',
    'default_elasticity': -0.5,  # Default price elasticity assumption
    'projection_months': 3,      # Project impact for next 3 months
    'segment_top_n': 10          # Show top N segments in charts
}

# Visualization Settings
VISUALIZATION_CONFIG = {
    'style': 'seaborn-whitegrid',
    'palette': 'husl',
    'figure_size': (12, 8),
    'dpi': 300,
    'font_size': 12
}