import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

import os
import csv

# Load tickers from CSV
TICKERS = []
csv_path = os.path.join(os.path.dirname(__file__), "tickers.csv")
if os.path.exists(csv_path):
    with open(csv_path, "r") as f:
        reader = csv.reader(f)
        next(reader) # skip header
        for row in reader:
            if row:
                TICKERS.append(row[0].strip())
else:
    # Fallback if file missing
    TICKERS = [
        "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"
    ]


def fetch_data(tickers, period="1y"):
    """
    Fetch historical data for tickers.
    """
    try:
        # yfinance download might be slow for 250 tickers via single call URL length limit
        # Chunking is safer
        data_frames = []
        chunk_size = 50
        for i in range(0, len(tickers), chunk_size):
            chunk = tickers[i:i+chunk_size]
            # print(f"Fetching chunk {i} to {i+chunk_size}...")
            df = yf.download(chunk, period=period, group_by="ticker", threads=True, progress=False)
            if not df.empty:
                data_frames.append(df)
        
        if not data_frames:
            return None
            
        # Combine if needed, but yfinance usually returns a combined DF structure. 
        # Actually concatting MultiIndex columns from different downloads is tricky.
        # So we might store them in a dictionary or just use one big download if yfinance handles it (it usually does via POST).
        
        # Let's try one big download first, yfinance uses POST requests now for large lists.
        data = yf.download(tickers, period=period, group_by="ticker", threads=True, progress=False)
        return data
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

def apply_bollinger_strategy(df):
    """
    Apply Bollinger Band Breakout Strategy.
    """
    # Standardize column access (handling MultiIndex from yfinance)
    if isinstance(df.columns, pd.MultiIndex):
        close = df['Close']
    else:
        close = df['Close']
        
    df = df.copy()
    
    # Calculation
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['std_20'] = df['Close'].rolling(window=20).std()
    df['Upper_Band'] = df['SMA_20'] + (2 * df['std_20'])
    df['Lower_Band'] = df['SMA_20'] - (2 * df['std_20'])
    
    # Signal
    # 1 = Buy, -1 = Sell, 0 = Hold
    df['Signal'] = 0
    
    # Breakout Buy
    df.loc[df['Close'] > df['Upper_Band'], 'Signal'] = 1
    
    # Calculate Confidence (Distance from Upper Band)
    with np.errstate(divide='ignore', invalid='ignore'):
         df['Breakout_Confidence'] = ((df['Close'] - df['Upper_Band']) / df['Upper_Band']) * 100
    df['Breakout_Confidence'] = df['Breakout_Confidence'].fillna(0)
    
    # Exit if below SMA 20 (Trend following exit)
    df.loc[df['Close'] < df['SMA_20'], 'Signal'] = -1
    
    return df

def apply_supertrend_strategy(df):
    """
    Apply Supertrend Strategy.
    """
    df = df.copy()
    
    # Basic data
    high = df['High'] if 'High' in df.columns else df['Close']
    low = df['Low'] if 'Low' in df.columns else df['Close']
    close = df['Close']
    
    # ATR Calculation
    tr1 = high - low
    tr2 = abs(high - close.shift(1))
    tr3 = abs(low - close.shift(1))
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=10).mean()
    
    hl2 = (high + low) / 2
    # Multiplier = 3
    final_upper = hl2 + (3 * atr)
    final_lower = hl2 - (3 * atr)
    
    # Supertrend Logic
    supertrend = np.zeros(len(df))
    direction = np.zeros(len(df)) # 1 = Up (Buy), -1 = Down (Sell)
    
    # Pre-convert to numpy for speed
    c_np = close.values
    fu_np = final_upper.values
    fl_np = final_lower.values
    
    # Initialize
    # Assuming first row is Uptrend
    supertrend[0] = fl_np[0] 
    direction[0] = 1
    
    for i in range(1, len(df)):
        if np.isnan(fu_np[i]) or np.isnan(fl_np[i]):
            supertrend[i] = np.nan
            continue
            
        # Previous values
        prev_st = supertrend[i-1]
        prev_dir = direction[i-1]
        prev_close = c_np[i-1]
        
        # Calculate Current Upper Band (Final)
        curr_upper = fu_np[i]
        curr_lower = fl_np[i]
        
        # Re-implementing standard logic properly:
        if i > 0:
            # UPPER
            if fu_np[i] < fu_np[i-1] or c_np[i-1] > fu_np[i-1]:
                final_upper_val = fu_np[i]
            else:
                final_upper_val = fu_np[i-1]
            fu_np[i] = final_upper_val # Update array in place for next iter
            
            # LOWER
            if fl_np[i] > fl_np[i-1] or c_np[i-1] < fl_np[i-1]:
                final_lower_val = fl_np[i]
            else:
                final_lower_val = fl_np[i-1]
            fl_np[i] = final_lower_val
            
            # TREND
            if prev_dir == 1: # Uptrend
                if c_np[i] < final_lower_val:
                    direction[i] = -1
                    supertrend[i] = final_upper_val
                else:
                    direction[i] = 1
                    supertrend[i] = final_lower_val
            else: # Downtrend
                if c_np[i] > final_upper_val:
                    direction[i] = 1
                    supertrend[i] = final_lower_val
                else:
                    direction[i] = -1
                    supertrend[i] = final_upper_val
                    
    df['Supertrend'] = supertrend
    df['Supertrend_Direction'] = direction

    # Map to generic Signal column
    # 1 (Buy/Uptrend), -1 (Sell/Downtrend)
    df['Signal'] = df['Supertrend_Direction']
    
    # Confidence for Supertrend could be distance from the trend line
    # If Uptrend, distance from Lower Band (Support) ?
    # Or just 0 for now as it wasn't specified
    df['Breakout_Confidence'] = 0
    
    return df

STRATEGIES = {
    "bollinger": apply_bollinger_strategy,
    "supertrend": apply_supertrend_strategy
}

def generate_signals(strategy_name="bollinger"):
    """
    Main function to get today's signals for the universe.
    """
    print(f"Fetching data for signals ({strategy_name})...")
    data = fetch_data(TICKERS, period="6mo")
    
    signals = []
    
    strategy_func = STRATEGIES.get(strategy_name, apply_bollinger_strategy)
    
    for ticker in TICKERS:
        try:
            # Handle yfinance multi-index dataframe structure
            df = data[ticker].copy() if len(TICKERS) > 1 else data.copy()
            
            if df.empty:
                continue
                
            df = strategy_func(df)
            
            last_row = df.iloc[-1]
            prev_row = df.iloc[-2]
            
            signal_type = "HOLD"
            # Check for NEW signals (crossover)
            # If today is buy and yesterday wasn't buy
            if last_row['Signal'] == 1 and prev_row['Signal'] != 1:
                signal_type = "BUY"
            elif last_row['Signal'] == -1 and prev_row['Signal'] != -1:
                signal_type = "SELL"
            
            if signal_type != "HOLD":
                signals.append({
                    "ticker": ticker,
                    "signal": signal_type,
                    "price": round(float(last_row['Close']), 2),
                    "date": last_row.name.strftime("%Y-%m-%d")
                })
                
        except Exception as e:
            # print(f"Error processing {ticker}: {e}")
            continue
            
    return signals

def run_backtest(start_date: str, initial_capital: float, strategy_name: str = "bollinger"):
    """
    Simulate the strategy from start_date to today.
    """
    print(f"--- STARTING BACKTEST: {start_date} with {initial_capital} using {strategy_name} ---")
    print(f"Time: {datetime.now()}")
    
    # 1. Fetch Data
    # Ensure start_date is parsed
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    # buffer for indicators (mocking 6 months prior for 200 SMA overlap if needed, 
    # but let's just fetch from start_date for simplicity and assume reliable data starts a bit later or fetch extra)
    fetch_start = start_dt - timedelta(days=365) 
    
    data = fetch_data(TICKERS, period=None) # We need custom start, yfinance period=None allows start/end
    # Actually fetch_data defined above hardcodes period if not passed? 
    # Let's override or use yf.download directly here for control
    
    # Re-download with specific start date
    try:
        data = yf.download(TICKERS, start=fetch_start.strftime("%Y-%m-%d"), group_by="ticker", threads=True, progress=False)
    except Exception as e:
        return {"error": str(e)}

    if data is None or data.empty:
        return {"error": "No data fetched"}

    # 2. Pre-calculate indicators for all
    # We need to iterate through time.
    # Structure: Dictionary of DataFrames with signals
    processed_data = {}
    
    strategy_func = STRATEGIES.get(strategy_name, apply_bollinger_strategy)
    
    for ticker in TICKERS:
        try:
            df = data[ticker].copy() if len(TICKERS) > 1 else data.copy()
            if df.empty: continue
            df = strategy_func(df)
            processed_data[ticker] = df
        except:
            continue

    # 3. Time-step simulation
    # Get all unique dates from one of the DFs
    all_dates = sorted(list(set(d.date() if hasattr(d, 'date') else d for d in list(processed_data.values())[0].index)))
    # Filter for dates >= start_dt
    sim_dates = [d for d in all_dates if pd.Timestamp(d) >= start_dt]
    
    cash = initial_capital
    holdings = {} # ticker: qty
    equity_curve = []
    trades_history = []
    
    # Daily loop
    for current_date in sim_dates:
        current_date_ts = pd.Timestamp(current_date)
        daily_value = cash
        
        # 1. Update Portfolio Value & Check Exits
        # We need to sell BEFORE we buy to free up cash, or standard order?
        # Let's do Exits first.
        
        # Snapshot of holdings to iterate safely
        current_holdings = list(holdings.keys())
        
        for ticker in current_holdings:
            df = processed_data.get(ticker)
            if df is None: continue
            
            # Get row for today
            try:
                row = df.loc[current_date_ts]
            except KeyError:
                continue # No data for this ticker today
                
            price = row['Close']
            
            # Select Signal
            signal = row['Signal']
                
            qty = holdings[ticker]
            
            # Update value
            daily_value += qty * price
            
            # Check Exit
            if signal == -1: # Sell Signal
                cash += qty * price
                del holdings[ticker]
                trades_history.append({
                    "date": current_date.strftime("%Y-%m-%d"),
                    "ticker": ticker,
                    "action": "SELL",
                    "quantity": qty,
                    "price": round(float(price), 2),
                    "value": round(float(qty * price), 2)
                })
        
        # 2. Check Entries
        # Simple Logic: Allocate uniform portion of current CASH to new buys?
        # Or fixed allocation per trade? 
        # Let's say max 10 positions, 10% capital each.
        
        # Find candidates
        buys = []
        for ticker in TICKERS:
            if ticker in holdings: continue # Already holding
            
            df = processed_data.get(ticker)
            if df is None: continue
            
            try:
                row = df.loc[current_date_ts]
                prev_row_idx = df.index.get_loc(current_date_ts) - 1
                if prev_row_idx < 0: continue
                prev_row = df.iloc[prev_row_idx]
                
                # Crossover Check / Signal Check
                signal_type = "HOLD"
                
                if row['Signal'] == 1 and prev_row['Signal'] != 1:
                    signal_type = "BUY"
                        
                if signal_type == "BUY":
                    buys.append((ticker, row['Close']))
            except:
                continue
                
        # Execute Buys
        for ticker, price in buys:
            if cash < (initial_capital * 0.05): break # No cash left
            
            # Dynamic Position Sizing
            # 1. Total Equity Estimate
            current_holdings_val = 0
            for t, h in holdings.items():
                if t in processed_data:
                    try:
                        current_holdings_val += h * processed_data[t].loc[current_date_ts]['Close']
                    except:
                         pass
            total_equity = cash + current_holdings_val
            
            # 2. Get Confidence
            try:
                # We need the confidence of the signal row (TODAY)
                 conf = processed_data[ticker].loc[current_date_ts]['Breakout_Confidence']
                 if conf < 0: conf = 0 
            except:
                conf = 0.0
                
            # 3. Calculate Allocation %
            # Base 3%, Max 10%
            # Logic: 3 + Confidence. Clamped at 10.
            allocation_pct = max(3.0, min(10.0, 3.0 + conf))
            
            target_amt = total_equity * (allocation_pct / 100.0)
            
            if cash > target_amt:
                qty = int(target_amt / price)
                if qty > 0:
                    cash -= qty * price
                    holdings[ticker] = qty
                    trades_history.append({
                        "date": current_date.strftime("%Y-%m-%d"),
                        "ticker": ticker,
                        "action": "BUY",
                        "quantity": qty,
                        "price": round(float(price), 2),
                        "value": round(float(qty * price), 2),
                        "confidence": round(float(conf), 2),
                        "allocation_pct": round(float(allocation_pct), 2)
                    })
        
        # Recalculate Daily Value after trades
        daily_equity = cash
        for t, q in holdings.items():
            try:
               p = processed_data[t].loc[current_date_ts]['Close']
               daily_equity += q * p
            except:
                pass # Should stick to last known price ideally
        
        equity_curve.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "equity": round(daily_equity, 2),
            "drawdown": 0 # calc later
        })
        
    # 4. Post-process Metrics
    if not equity_curve:
        return {"error": "No simulation data generated"}
        
    # Sanitize results for JSON compliance (replace NaN with None)
    eq_df = pd.DataFrame(equity_curve)
    eq_df['peak'] = eq_df['equity'].cummax()
    eq_df['drawdown'] = ((eq_df['equity'] - eq_df['peak']) / eq_df['peak']) * 100
    
    # Final Metrics
    final_equity = equity_curve[-1]['equity']
    total_ret = ((final_equity - initial_capital) / initial_capital) * 100
    max_dd = eq_df['drawdown'].min()
    
    # Sharpe (approx daily)
    eq_df['pct_change'] = eq_df['equity'].pct_change()
    sharpe = (eq_df['pct_change'].mean() / eq_df['pct_change'].std()) * np.sqrt(252) if eq_df['pct_change'].std() != 0 else 0
    
    # Final Holdings List
    final_holdings_list = []
    # We need the LAST date to get simple close price for the holdings
    last_sim_date = pd.Timestamp(sim_dates[-1])
    for t, q in holdings.items():
        try:
            last_price = processed_data[t].loc[last_sim_date]['Close']
            final_holdings_list.append({
                "ticker": t,
                "quantity": q,
                "price": round(float(last_price), 2),
                "value": round(float(q * last_price), 2)
            })
        except:
             pass


    def clean_nan(obj):
        if isinstance(obj, float):
            return 0.0 if np.isnan(obj) or np.isinf(obj) else obj
        if isinstance(obj, dict):
            return {k: clean_nan(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [clean_nan(i) for i in obj]
        return obj

    return clean_nan({
        "metrics": {
            "total_return": round(total_ret, 2),
            "max_drawdown": round(max_dd, 2),
            "sharpe_ratio": round(sharpe, 2),
            "final_equity": round(final_equity, 2)
        },
        "curve": eq_df[['date', 'equity', 'drawdown']].to_dict(orient='records'),
        "trades": trades_history,
        "holdings": final_holdings_list
    })
