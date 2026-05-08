import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_synthetic_data(rows=1000):
    print("Generating synthetic e-commerce dataset...")
    np.random.seed(42)
    
    categories = {
        'Electronics': {'price_range': (100, 1000), 'cost_range': (70, 800)},
        'Clothing': {'price_range': (20, 100), 'cost_range': (10, 50)},
        'Home & Kitchen': {'price_range': (30, 300), 'cost_range': (20, 200)},
        'Books': {'price_range': (10, 50), 'cost_range': (5, 30)}
    }
    regions = ['North America', 'Europe', 'Asia-Pacific', 'LATAM']
    
    data = []
    start_date = datetime(2023, 1, 1)
    
    for i in range(rows):
        cat = np.random.choice(list(categories.keys()))
        price = np.random.uniform(*categories[cat]['price_range'])
        cost = np.random.uniform(*categories[cat]['cost_range'])
        # Ensure cost is always less than price for realism, occasionally create losses
        if np.random.random() > 0.95: 
            cost = price * 1.1 # Simulate a loss-leader or error
            
        data.append({
            'OrderID': 1000 + i,
            'Date': start_date + timedelta(days=np.random.randint(0, 365)),
            'CustomerID': np.random.randint(1, 200),
            'Category': cat,
            'Quantity': np.random.randint(1, 5),
            'UnitPrice': round(price, 2),
            'UnitCost': round(cost, 2),
            'Region': np.random.choice(regions)
        })
        
    df = pd.DataFrame(data)
    df['Revenue'] = df['Quantity'] * df['UnitPrice']
    df['TotalCost'] = df['Quantity'] * df['UnitCost']
    df['Profit'] = df['Revenue'] - df['TotalCost']
    df['ProfitMargin'] = (df['Profit'] / df['Revenue']) * 100
    
    return df

def perform_bi_analysis(df):
    print("Performing Deep BI Analysis...")
    
    # 1. Monthly Revenue Growth
    df['Month'] = df['Date'].dt.to_period('M')
    monthly_sales = df.groupby('Month')['Revenue'].sum().reset_index()
    monthly_sales['MoM_Growth'] = monthly_sales['Revenue'].pct_change() * 100
    
    # 2. Category Performance (BCG Matrix Style)
    cat_analysis = df.groupby('Category').agg({
        'Revenue': 'sum',
        'Profit': 'sum',
        'OrderID': 'count'
    }).rename(columns={'OrderID': 'Volume'})
    cat_analysis['AvgMargin'] = (cat_analysis['Profit'] / cat_analysis['Revenue']) * 100
    
    # 3. Regional AOV (Average Order Value)
    regional_aov = df.groupby('Region')['Revenue'].mean().sort_values(ascending=False)
    
    # 4. Low Margin Alerts (Identifying "Leakage")
    leakage = df[df['ProfitMargin'] < 0][['OrderID', 'Category', 'ProfitMargin']]
    
    return monthly_sales, cat_analysis, regional_aov, leakage

def main():
    df = generate_synthetic_data()
    monthly, categories, regional, leakage = perform_bi_analysis(df)
    
    print("\n" + "="*50)
    print("🚀 EXECUTIVE BUSINESS INSIGHTS REPORT")
    print("="*50)
    
    print("\n📈 MONTHLY REVENUE TRENDS (First 5 months):")
    print(monthly.head().to_string(index=False))
    
    print("\n📦 CATEGORY PERFORMANCE:")
    print(categories.to_string())
    
    print("\n🌍 REGIONAL AVERAGE ORDER VALUE (AOV):")
    print(regional.to_string())
    
    print("\n⚠️ PROFITABILITY LEAKAGE (Negative Margin Orders):")
    print(f"Total loss-making orders: {len(leakage)}")
    if not leakage.empty:
        print(leakage.head().to_string(index=False))
    
    # Final Business Verdict
    top_cat = categories['Revenue'].idxmax()
    worst_margin = categories['AvgMargin'].idxmin()
    
    print("\n" + "-"*50)
    print(f"💡 STRATEGIC VERDICT:")
    print(f"- Scale up the '{top_cat}' category to maximize growth.")
    print(f"- Review pricing/supply chain for '{worst_margin}' to fix margin leakage.")
    print("-"*50)
    
    # Save detailed report
    df.to_csv("business_intelligence_report.csv", index=False)
    print("\n✅ Full BI dataset saved to business_intelligence_report.csv")

if __name__ == "__main__":
    main()
