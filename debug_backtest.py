import requests
import json

url = "http://localhost:8002/backtest"
payload = {
    "start_date": "2024-01-01",
    "initial_capital": 100000
}

try:
    response = requests.post(url, json=payload)
    data = response.json()
    
    print("Keys in response:", data.keys())
    
    if "trades" in data:
        print(f"Number of trades: {len(data['trades'])}")
        if len(data['trades']) > 0:
            print("First trade:", data['trades'][0])
            for t in data['trades'][:5]:
                print(f"Ticker: {t['ticker']}, Action: {t['action']}, Conf: {t.get('confidence', 'N/A')}, Alloc%: {t.get('allocation_pct', 'N/A')}")
    else:
        print("No 'trades' key in response")
        
    if "holdings" in data:
         print(f"Number of holdings: {len(data['holdings'])}")
         print("Holdings:", data['holdings'])
    else:
        print("No 'holdings' key in response")

except Exception as e:
    print("Error:", e)
