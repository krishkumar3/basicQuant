from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Base = declarative_base()

class Portfolio(Base):
    __tablename__ = "portfolio"
    id = Column(Integer, primary_key=True, index=True)
    cash = Column(Float, default=0.0)
    initial_capital = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

class Trade(Base):
    __tablename__ = "trades"
    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolio.id"))
    ticker = Column(String)
    action = Column(String) # BUY / SELL
    price = Column(Float)
    quantity = Column(Integer)
    date = Column(DateTime, default=datetime.utcnow)
    
    portfolio = relationship("Portfolio", backref="trades")

class Holding(Base):
    __tablename__ = "holdings"
    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolio.id"))
    ticker = Column(String)
    quantity = Column(Integer)
    average_price = Column(Float)
    
    portfolio = relationship("Portfolio", backref="holdings")

# Database Setup
DATABASE_URL = "sqlite:///./quant_system.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
