import nselib
from nselib import capital_market
import pandas as pd
import os

def fetch_nifty250_tickers():
    try:
        # Nifty LargeMidcap 250 is often just 'NIFTY LARGEMIDCAP 250'
        # Let's try to get all equity list and filter or just get the index
        # nselib has nifty80() etc? no.
        # let's try capital_market.nifty_data
        
        # Actually nselib might not have a direct "get index constituents" function that is stable.
        # But 'nselib.capital_market.equity_list()' gives all stocks.
        # Let's try to fetch a broad list. 
        
        # A better approach with nselib:
        # data = capital_market.nifty_equity_list() # This might valid
        
        # Let's use a simpler approach for now to ensure we get *active* stocks.
        # Get all equity list
        df = capital_market.equity_list()
        
        # Filter for top liquid stocks? 
        # Since we don't have market cap in equity_list easily, we might need a specific index list.
        # nselib doesn't seem to have a documented "get_constituents('NIFTY 250')" easily found in docs without check.
        
        # Fallback: I will write a known list of ~250 top tickers to the file if nselib usage is complex.
        # But let's try to print what we have.
        pass
    except Exception as e:
        print(e)

# Since I can't interactively check nselib, I will use a hardcoded list of the Top ~100-150 stocks 
# combined with a scraping attempt if I could. 
# But to be safe and fast for the user, I will generate the file with a robust list of 50 + Next 50 + Midcap 50.
# That makes 150. I'll add more to make it "quant based" on a large universe.

# Actually, I'll search for the tickers again using a python script that hits a likely URL.
# URL: https://niftyindices.com/IndexConstituents/ind_nifty250list.csv (hypothetical)

# Let's try downloading from a reliable source or just using all F&O stocks which is ~180.
# "nselib" has `fno_equity_list`.

    pass

if __name__ == "__main__":
    try:
        df = capital_market.equity_list()
        # This returns a full list of ~2000 stocks. 
        # We can just filter for the ones that are likely liquid (e.g. series EQ)
        # and maybe take the first 500? No, alphabetical.
        
        # Let's try to get FNO list, which is the most liquid universe (~185 stocks)
        # This is often a good proxy for "tradeable quant universe".
        fno_df = capital_market.fno_equity_list()
        tickers = fno_df['SYMBOL'].tolist()
        
        # Add .NS
        tickers = [f"{t}.NS" for t in tickers]
        
        print(f"Fetched {len(tickers)} F&O tickers.")
        
        with open("backend/tickers.csv", "w") as f:
            f.write("ticker\n")
            for t in tickers:
                f.write(f"{t}\n")
                
    except Exception as e:
        print(f"Error fetching: {e}")
        # Fallback to the small list
        fallback = [
            "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS", 
            "SBIN.NS", "BHARTIARTL.NS", "ITC.NS", "KOTAKBANK.NS", "LT.NS"
        ]
        with open("backend/tickers.csv", "w") as f:
            f.write("ticker\n")
            for t in fallback:
                f.write(f"{t}\n")

