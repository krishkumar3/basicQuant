from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import portfolio as pf
import strategy as st

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Init DB
pf.init_db()

# Pydantic Models
class InitCapitalRequest(BaseModel):
    amount: float

class Signal(BaseModel):
    ticker: str
    signal: str
    price: float
    date: str

class PortfolioResponse(BaseModel):
    cash: float
    holdings: List[dict]
    total_value: float

# Routes
@app.get("/")
def read_root():
    return {"status": "Quant System Active"}

@app.post("/initialize")
def initialize_portfolio(req: InitCapitalRequest, db: Session = Depends(pf.get_db)):
    # Reset/Create portfolio
    # For simplicity, we'll just create a new one or update the first one
    p = db.query(pf.Portfolio).first()
    if not p:
        p = pf.Portfolio(cash=req.amount, initial_capital=req.amount)
        db.add(p)
    else:
        p.cash = req.amount
        p.initial_capital = req.amount
        # Clear holdings/trades? keeping it simple for now
        
    db.commit()
    return {"message": "Portfolio Initialized", "capital": req.amount}

@app.get("/signals")
def get_daily_signals():
    signals = st.generate_signals()
    return signals

@app.get("/portfolio")
def get_portfolio(db: Session = Depends(pf.get_db)):
    p = db.query(pf.Portfolio).first()
    if not p:
        return {"cash": 0, "holdings": [], "total_value": 0}
    
    holdings = db.query(pf.Holding).filter(pf.Holding.portfolio_id == p.id).all()
    holdings_list = []
    
    # Fetch current prices to calc total value
    # optimization: fetch all needed tickers in one go
    current_value = p.cash
    
    for h in holdings:
        # For real-time value, we'd need to fetch price again. 
        # Using a mock or last price for speed in this prototype
        # In prod: st.get_current_price(h.ticker)
        market_value = h.quantity * h.average_price # Placeholder for current price
        current_value += market_value
        holdings_list.append({
            "ticker": h.ticker,
            "quantity": h.quantity,
            "avg_price": h.average_price,
            "market_value": market_value
        })
        
    return {
        "cash": p.cash,
        "holdings": holdings_list,
        "total_value": current_value
    }

@app.post("/execute_trade")
def execute_trade(ticker: str, action: str, quantity: int, price: float, db: Session = Depends(pf.get_db)):
    p = db.query(pf.Portfolio).first()
    if not p:
        raise HTTPException(status_code=400, detail="Initialize portfolio first")
        
    cost = quantity * price
    
    if action == "BUY":
        if p.cash < cost:
            raise HTTPException(status_code=400, detail="Insufficient funds")
        p.cash -= cost
        
        # Update holding
        h = db.query(pf.Holding).filter(pf.Holding.portfolio_id == p.id, pf.Holding.ticker == ticker).first()
        if h:
            total_qty = h.quantity + quantity
            avg_price = ((h.quantity * h.average_price) + cost) / total_qty
            h.quantity = total_qty
            h.average_price = avg_price
        else:
            h = pf.Holding(portfolio_id=p.id, ticker=ticker, quantity=quantity, average_price=price)
            db.add(h)
            
    elif action == "SELL":
        h = db.query(pf.Holding).filter(pf.Holding.portfolio_id == p.id, pf.Holding.ticker == ticker).first()
        if not h or h.quantity < quantity:
             raise HTTPException(status_code=400, detail="Insufficient holdings")
        
        p.cash += cost
        h.quantity -= quantity
        if h.quantity == 0:
            db.delete(h)
            
    # Record trade
    t = pf.Trade(portfolio_id=p.id, ticker=ticker, action=action, price=price, quantity=quantity)
    db.add(t)
    
    db.commit()
    return {"status": "Executed", "new_cash": p.cash}

class BacktestRequest(BaseModel):
    start_date: str
    initial_capital: float
    strategy: str = "bollinger"

@app.post("/backtest")
def run_backtest_endpoint(req: BacktestRequest):
    result = st.run_backtest(req.start_date, req.initial_capital, req.strategy)
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
