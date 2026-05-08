import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression

def generate_synthetic_data(rows=1000):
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
        if np.random.random() > 0.95:
            cost = price * 1.1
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

def get_bi_metrics(price_mod=1.0, cost_mod=1.0):
    df = generate_synthetic_data()
    
    # Apply Simulation Modifiers
    df['Revenue'] = df['Revenue'] * price_mod
    df['TotalCost'] = df['TotalCost'] * cost_mod
    df['Profit'] = df['Revenue'] - df['TotalCost']
    df['ProfitMargin'] = (df['Profit'] / df['Revenue']) * 100
    
    # Monthly Revenue
    df['Month'] = df['Date'].dt.to_period('M')
    monthly = df.groupby('Month')['Revenue'].sum().reset_index()
    monthly = monthly.sort_values('Month')
    
    # ML Forecasting
    X = np.array(range(len(monthly))).reshape(-1, 1)
    y = monthly['Revenue'].values
    model = LinearRegression().fit(X, y)
    
    future_X = np.array(range(len(monthly), len(monthly) + 3)).reshape(-1, 1)
    predictions = model.predict(future_X)
    
    last_month = monthly['Month'].iloc[-1]
    future_months = [(last_month + i).strftime('%Y-%m') for i in range(1, 4)]
    past_months = [m.strftime('%Y-%m') for m in monthly['Month']]
    
    # Category Performance
    cat_perf = df.groupby('Category').agg({
        'Revenue': 'sum',
        'Profit': 'sum',
        'OrderID': 'count'
    }).rename(columns={'OrderID': 'Volume'})
    cat_perf['AvgMargin'] = (cat_perf['Profit'] / cat_perf['Revenue']) * 100
    cat_perf = cat_perf.reset_index()

    # Regional AOV
    regional = df.groupby('Region')['Revenue'].mean().sort_values(ascending=False).reset_index()
    regional.columns = ['Region', 'AOV']

    # Leakage
    leakage_count = len(df[df['ProfitMargin'] < 0])
    
    top_cat = cat_perf.loc[cat_perf['Revenue'].idxmax()]['Category']
    worst_margin_cat = cat_perf.loc[cat_perf['AvgMargin'].idxmin()]['Category']
    
    return {
        'monthly': {
            'labels': past_months,
            'values': y.tolist()
        },
        'forecast': {
            'labels': future_months,
            'values': predictions.tolist()
        },
        'categories': cat_perf.to_dict(orient='records'),
        'regional': regional.to_dict(orient='records'),
        'leakage_count': leakage_count,
        'projected_revenue': round(predictions[-1], 2),
        'verdict': f"Scale up '{top_cat}' for growth, but fix pricing for '{worst_margin_cat}' to stop margin leakage."
    }
