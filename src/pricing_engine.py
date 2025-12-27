# src/pricing_engine.py - UPDATED VERSION
"""
pricing_engine.py
Core pricing logic and calculations
"""
import pandas as pd
import numpy as np

class PricingEngine:
    def __init__(self, data):
        if data is None or data.empty:
            print("⚠️ Warning: No data provided to PricingEngine")
            self.data = pd.DataFrame()
        else:
            self.data = data
        self.recommendations = None
    
    def calculate_base_price(self, row):
        """
        Calculate base price using cost-plus method
        """
        base_cost = row.get('Total_Cost', 0)
        target_margin = row.get('Target_Gross_Margin_%', 0.35)
        
        if target_margin > 0 and target_margin < 1:
            base_price = base_cost / (1 - target_margin)
        else:
            base_price = base_cost * 1.35  # Default 35% margin
        
        return base_price
    
    def calculate_demand_factor(self, row):
        """
        Calculate demand factor based on sales performance
        """
        # Use conversion rate
        conv_rate = row.get('Conversion_Rate_%', 0)
        if conv_rate > 10:  # High conversion
            return 1.10
        elif conv_rate > 5:
            return 1.05
        elif conv_rate < 1:  # Low conversion
            return 0.90
        else:
            return 1.00
    
    def calculate_inventory_factor(self, row):
        """
        Calculate inventory factor based on inventory levels
        """
        days_supply = row.get('days-of-supply', 0)
        
        if days_supply < 30:  # Low inventory
            return 1.15
        elif days_supply > 90:  # High inventory
            return 0.85
        elif days_supply > 180:  # Very high inventory
            return 0.70
        else:  # Optimal inventory
            return 1.00
    
    def calculate_competition_factor(self, row):
        """
        Calculate competition factor based on competitor prices
        """
        current_price = row.get('Current_Price', 0)
        avg_competitor = row.get('Avg_Competitor_Price', 0)
        
        if avg_competitor > 0 and current_price > 0:
            price_ratio = current_price / avg_competitor
            
            if price_ratio < 0.9:  # We're much cheaper
                return 1.10
            elif price_ratio > 1.1:  # We're much more expensive
                return 0.90
            else:  # Competitive pricing
                return 1.00
        else:
            return 1.00
    
    def calculate_returns_factor(self, row):
        """
        Calculate factor based on return rates
        """
        return_rate = row.get('Return_Rate_%', 0)
        
        if return_rate > 20:  # Very high returns
            return 0.85
        elif return_rate > 10:  # High returns
            return 0.90
        elif return_rate < 2:  # Low returns
            return 1.05
        else:  # Normal returns
            return 1.00
    
    def calculate_ads_factor(self, row):
        """
        Calculate factor based on ads performance
        """
        roas = row.get('roasClicks7d', 0)
        
        if roas > 5:  # Excellent ROAS
            return 1.10
        elif roas > 2:  # Good ROAS
            return 1.05
        elif roas < 1:  # Poor ROAS
            return 0.95
        else:
            return 1.00
    
    def calculate_product_role_factor(self, row):
        """
        Calculate factor based on product role
        """
        product_role = str(row.get('Product Role', '')).lower()
        
        if 'seasonal' in product_role:
            days_supply = row.get('days-of-supply', 0)
            if days_supply > 60:  # If high inventory for seasonal
                return 0.80
            else:
                return 1.20  # Higher margin for seasonal
        elif 'core' in product_role:
            return 1.00
        else:
            return 1.00
    
    def calculate_recommended_price(self, row):
        """
        Calculate recommended price using all factors
        """
        try:
            # Get base price
            base_price = self.calculate_base_price(row)
            
            # Calculate all factors
            demand_factor = self.calculate_demand_factor(row)
            inventory_factor = self.calculate_inventory_factor(row)
            competition_factor = self.calculate_competition_factor(row)
            returns_factor = self.calculate_returns_factor(row)
            ads_factor = self.calculate_ads_factor(row)
            role_factor = self.calculate_product_role_factor(row)
            
            # Calculate weighted factor
            total_factor = (demand_factor * 0.25 +
                           inventory_factor * 0.25 +
                           competition_factor * 0.20 +
                           returns_factor * 0.15 +
                           ads_factor * 0.10 +
                           role_factor * 0.05)
            
            # Get current price
            current_price = row.get('Current_Price', 0)
            if current_price <= 0:
                current_price = base_price
            
            # Apply factor to current price
            recommended_price = current_price * total_factor
            
            # Ensure minimum margin
            min_margin = row.get('Minimum_Acceptable_Margin_%', 0.20)
            total_cost = row.get('Total_Cost', 0)
            min_margin_price = total_cost / (1 - min_margin) if min_margin < 1 else total_cost * 1.20
            recommended_price = max(recommended_price, min_margin_price)
            
            # Round to 2 decimal places
            recommended_price = round(recommended_price, 2)
            
            # Determine price action
            price_change_pct = 0
            if current_price > 0:
                price_change_pct = ((recommended_price - current_price) / current_price) * 100
            
            if price_change_pct > 5:
                action = "Increase"
                reason = self.get_increase_reason(row, demand_factor, inventory_factor, 
                                                competition_factor, returns_factor, ads_factor)
            elif price_change_pct < -5:
                action = "Decrease"
                reason = self.get_decrease_reason(row, demand_factor, inventory_factor,
                                                competition_factor, returns_factor, ads_factor)
            else:
                action = "Maintain"
                reason = "Price is already optimal"
            
            return pd.Series({
                'Recommended_Price': recommended_price,
                'Price_Change_%': price_change_pct,
                'Action': action,
                'Reason': reason,
                'Base_Price': base_price,
                'Demand_Factor': demand_factor,
                'Inventory_Factor': inventory_factor,
                'Competition_Factor': competition_factor,
                'Returns_Factor': returns_factor,
                'Ads_Factor': ads_factor,
                'Role_Factor': role_factor,
                'Total_Factor': total_factor
            })
        except Exception as e:
            print(f"Error calculating price for SKU {row.get('SKU', 'Unknown')}: {e}")
            return pd.Series({
                'Recommended_Price': row.get('Current_Price', 0),
                'Price_Change_%': 0,
                'Action': 'Maintain',
                'Reason': 'Error in calculation',
                'Base_Price': 0,
                'Demand_Factor': 1.0,
                'Inventory_Factor': 1.0,
                'Competition_Factor': 1.0,
                'Returns_Factor': 1.0,
                'Ads_Factor': 1.0,
                'Role_Factor': 1.0,
                'Total_Factor': 1.0
            })
    
    def get_increase_reason(self, row, demand_factor, inventory_factor, 
                          competition_factor, returns_factor, ads_factor):
        reasons = []
        
        if demand_factor > 1.05:
            reasons.append("High demand/conversion")
        if inventory_factor > 1.05:
            reasons.append("Low inventory levels")
        if competition_factor > 1.05:
            reasons.append("Priced below competitors")
        if returns_factor > 1.02:
            reasons.append("Low return rate")
        if ads_factor > 1.05:
            reasons.append("Strong ads performance")
        
        return "; ".join(reasons) if reasons else "General price optimization"
    
    def get_decrease_reason(self, row, demand_factor, inventory_factor,
                          competition_factor, returns_factor, ads_factor):
        reasons = []
        
        if demand_factor < 0.95:
            reasons.append("Low demand/conversion")
        if inventory_factor < 0.95:
            reasons.append("High inventory levels")
        if competition_factor < 0.95:
            reasons.append("Priced above competitors")
        if returns_factor < 0.95:
            reasons.append("High return rate")
        if ads_factor < 0.95:
            reasons.append("Poor ads performance")
        
        return "; ".join(reasons) if reasons else "General price optimization"
    
    def generate_recommendations(self):
        """
        Generate pricing recommendations for all SKUs
        """
        print("🧮 Generating pricing recommendations...")
        
        if self.data.empty:
            print("❌ No data available for pricing recommendations")
            return pd.DataFrame()
        
        # Apply pricing logic to each row
        recommendations = self.data.apply(self.calculate_recommended_price, axis=1)
        
        # Combine with original data
        self.recommendations = pd.concat([self.data, recommendations], axis=1)
        
        # Summary statistics
        print(f"\n📈 Pricing Recommendations Summary:")
        print(f"Total SKUs: {len(self.recommendations)}")
        
        increase_count = len(self.recommendations[self.recommendations['Action'] == 'Increase'])
        decrease_count = len(self.recommendations[self.recommendations['Action'] == 'Decrease'])
        maintain_count = len(self.recommendations[self.recommendations['Action'] == 'Maintain'])
        
        print(f"SKUs recommended for price increase: {increase_count}")
        print(f"SKUs recommended for price decrease: {decrease_count}")
        print(f"SKUs to maintain current price: {maintain_count}")
        
        avg_change = self.recommendations['Price_Change_%'].mean()
        print(f"Average price change: {avg_change:.2f}%")
        
        return self.recommendations
    
    def export_recommendations(self, filename='outputs/recommended_prices.csv'):
        """
        Export recommendations to CSV
        """
        if self.recommendations is None or self.recommendations.empty:
            print("❌ No recommendations generated yet. Run generate_recommendations() first.")
            return None
        
        # Select key columns for export
        export_cols = [
            'SKU', 'Product_description', 'Product Role',
            'Current_Price', 'Recommended_Price', 'Price_Change_%', 'Action', 'Reason',
            'Total_Cost', 'Current_Margin_%', 'Target_Gross_Margin_%'
        ]
        
        # Add optional columns if they exist
        optional_cols = ['Avg_Competitor_Price', 'Conversion_Rate_%', 'days-of-supply',
                        'Return_Rate_%', 'roasClicks7d']
        
        for col in optional_cols:
            if col in self.recommendations.columns:
                export_cols.append(col)
        
        # Filter to available columns
        available_cols = [col for col in export_cols if col in self.recommendations.columns]
        export_df = self.recommendations[available_cols]
        
        # Sort by price change magnitude
        export_df['Abs_Change'] = abs(export_df['Price_Change_%'])
        export_df = export_df.sort_values('Abs_Change', ascending=False)
        export_df = export_df.drop('Abs_Change', axis=1)
        
        # Save to CSV
        export_df.to_csv(filename, index=False)
        print(f"✅ Recommendations exported to {filename}")
        
        return export_df