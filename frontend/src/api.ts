import axios from 'axios';

const API_URL = 'http://localhost:8006';

export interface Signal {
    ticker: string;
    signal: string;
    price: number;
    date: string;
}

export interface Holding {
    ticker: string;
    quantity: number;
    avg_price: number;
    market_value: number;
}

export interface PortfolioData {
    cash: number;
    holdings: Holding[];
    total_value: number;
}

export const api = {
    initialize: async (amount: number) => {
        return axios.post(`${API_URL}/initialize`, { amount });
    },
    getSignals: async () => {
        return axios.get<Signal[]>(`${API_URL}/signals`);
    },
    getPortfolio: async () => {
        return axios.get<PortfolioData>(`${API_URL}/portfolio`);
    },
    executeTrade: async (ticker: string, action: 'BUY' | 'SELL', quantity: number, price: number) => {
        return axios.post(`${API_URL}/execute_trade`, null, {
            params: { ticker, action, quantity, price }
        });
    },
};

export const runBacktest = async (startDate: string, initialCapital: number, strategy: string = 'bollinger') => {
    const response = await axios.post(`${API_URL}/backtest`, {
        start_date: startDate,
        initial_capital: initialCapital,
        strategy: strategy
    });
    return response.data;
};
