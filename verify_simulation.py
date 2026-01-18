import requests
import pandas as pd


API_URL = "http://localhost:8005/backtest"

def run_verification():
    print("Sending Backtest Request for 2025-06-01...")
    try:
        response = requests.post(API_URL, json={"start_date": "2025-06-01", "initial_capital": 100000}, timeout=120)
        response.raise_for_status()
        data = response.json()
        
        if "error" in data:
            print(f"Error from API: {data['error']}")
            return

        print("Simulation Completed Successfully.")
        print("-" * 30)
        
        # Metrics
        print("Metrics:")
        for k, v in data['metrics'].items():
            print(f"  {k}: {v}")
            
        # Trades
        trades = data.get('trades', [])
        print(f"\nTotal Trades Executed: {len(trades)}")
        if trades:
            df_trades = pd.DataFrame(trades)
            print("\nSample Trades (First 5):")
            print(df_trades[['date', 'ticker', 'action', 'quantity', 'price', 'allocation_pct']].head().to_string())
            
        # Holdings
        holdings = data.get('holdings', [])
        print(f"\nFinal Holdings: {len(holdings)}")
        if holdings:
            df_holdings = pd.DataFrame(holdings)
            print(df_holdings[['ticker', 'quantity', 'value']].to_string())

    except Exception as e:
        print(f"Verification Failed: {e}")

if __name__ == "__main__":
    run_verification()
