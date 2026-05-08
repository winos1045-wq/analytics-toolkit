import requests
import pandas as pd
from datetime import datetime

def fetch_crypto_data():
    print("Fetching live data from CoinGecko...")
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 5,
        "page": 1,
        "sparkline": False,
        "price_change_percentage": "24h"
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return None

def analyze_trends(data):
    print("Analyzing market trends...")
    processed_data = []
    
    for coin in data:
        name = coin['name']
        symbol = coin['symbol'].upper()
        price = coin['current_price']
        change_24h = coin['price_change_percentage_24h']
        
        # Trend logic
        if change_24h > 1.0:
            trend = "Bullish 🚀"
        elif change_24h < -1.0:
            trend = "Bearish 📉"
        else:
            trend = "Stable ↔️"
            
        processed_data.append({
            "Name": name,
            "Symbol": symbol,
            "Price (USD)": price,
            "24h Change (%)": round(change_24h, 2) if change_24h else 0,
            "Trend": trend,
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    return pd.DataFrame(processed_data)

def main():
    data = fetch_crypto_data()
    if data:
        df = analyze_trends(data)
        print("\n--- Market Summary ---")
        print(df.to_string(index=False))
        
        filename = "crypto_report.csv"
        df.to_csv(filename, index=False)
        print(f"\n✅ Report successfully saved to {filename}")
    else:
        print("Failed to retrieve data. Please try again later.")

if __name__ == "__main__":
    main()
