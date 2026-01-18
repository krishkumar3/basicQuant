import React, { useEffect, useState } from 'react';
import { api } from '../api';
import type { Signal, PortfolioData } from '../api';
import { TrendingUp, Activity, DollarSign, PieChart, ArrowUpRight, ArrowDownRight, RefreshCw } from 'lucide-react';

import BacktestView from './BacktestView';

const Dashboard: React.FC = () => {
    const [activeTab, setActiveTab] = useState<'dashboard' | 'backtest'>('dashboard');
    const [portfolio, setPortfolio] = useState<PortfolioData | null>(null);
    const [signals, setSignals] = useState<Signal[]>([]);
    const [capitalInput, setCapitalInput] = useState<number>(100000);
    const [loading, setLoading] = useState(false);
    const [tradeProcessing, setTradeProcessing] = useState<string | null>(null);

    const refreshData = async () => {
        setLoading(true);
        try {
            const p = await api.getPortfolio();
            setPortfolio(p.data);
            const s = await api.getSignals();
            setSignals(s.data);
        } catch (e) {
            console.error("Failed to fetch data", e);
        } finally {
            setLoading(false);
        }
    };

    const handleInitialize = async () => {
        await api.initialize(capitalInput);
        refreshData();
    };

    const handleTrade = async (s: Signal) => {
        if (!portfolio) return;
        setTradeProcessing(s.ticker);
        try {
            // Simple quantity logic: allocate 10% of cash or max possible
            // Buying
            if (s.signal === 'BUY') {
                const allocation = portfolio.cash * 0.1;
                const qty = Math.floor(allocation / s.price);
                if (qty > 0) {
                    await api.executeTrade(s.ticker, 'BUY', qty, s.price);
                } else {
                    alert("Insufficient cash for allocation");
                }
            } else if (s.signal === 'SELL') {
                // For simplicity, sell all holdings of this ticker
                const holding = portfolio.holdings.find(h => h.ticker === s.ticker);
                if (holding) {
                    await api.executeTrade(s.ticker, 'SELL', holding.quantity, s.price);
                }
            }
            await refreshData();
        } catch (e) {
            console.error(e);
            alert("Trade failed");
        } finally {
            setTradeProcessing(null);
        }
    };

    useEffect(() => {
        if (activeTab === 'dashboard') {
            refreshData();
        }
    }, [activeTab]);

    // Metrics calculation
    const initialCapital = 100000; // Tracked properly in backend in real app, here we assume reset for demo if p is null
    const totalReturn = portfolio ? ((portfolio.total_value - initialCapital) / initialCapital) * 100 : 0;

    return (
        <div className="min-h-screen bg-background text-text p-8 font-sans">
            <header className="mb-8 flex justify-between items-center">
                <div>
                    <h1 className="text-3xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
                        QuantAlpha India
                    </h1>
                    <p className="text-muted">High Reward Algorithmic Trading System</p>
                </div>

                {/* Tab Navigation */}
                <div className="flex bg-surface rounded-lg p-1 border border-white/5">
                    <button
                        onClick={() => setActiveTab('dashboard')}
                        className={`px-4 py-2 rounded-md text-sm font-medium transition ${activeTab === 'dashboard' ? 'bg-primary text-white shadow' : 'text-muted hover:text-white'}`}
                    >
                        Live Dashboard
                    </button>
                    <button
                        onClick={() => setActiveTab('backtest')}
                        className={`px-4 py-2 rounded-md text-sm font-medium transition ${activeTab === 'backtest' ? 'bg-primary text-white shadow' : 'text-muted hover:text-white'}`}
                    >
                        Backtest
                    </button>
                </div>
            </header>

            {activeTab === 'dashboard' ? (
                <>
                    {/* Dashboard Controls */}
                    <div className="flex justify-end gap-4 items-center mb-6">
                        <input
                            type="number"
                            value={capitalInput}
                            onChange={(e) => setCapitalInput(Number(e.target.value))}
                            className="bg-surface border border-muted/20 rounded px-4 py-2 text-sm focus:outline-none focus:border-primary"
                        />
                        <button
                            onClick={handleInitialize}
                            className="bg-primary/20 text-primary px-4 py-2 rounded-lg hover:bg-primary/30 transition text-sm font-medium"
                        >
                            Reset Capital
                        </button>
                        <button onClick={refreshData} className="p-2 bg-surface rounded-full hover:bg-white/5 transition">
                            <RefreshCw size={20} className={loading ? "animate-spin" : ""} />
                        </button>
                    </div>

                    {/* Metrics Grid */}
                    <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
                        <MetricCard
                            label="Total Portfolio Value"
                            value={`₹${portfolio?.total_value.toLocaleString() ?? '0'}`}
                            subValue={portfolio ? `Cash: ₹${portfolio.cash.toLocaleString()}` : 'Loading...'}
                            icon={<DollarSign className="text-success" />}
                        />
                        <MetricCard
                            label="Total Return"
                            value={`${totalReturn.toFixed(2)}%`}
                            subValue="All-time"
                            icon={<TrendingUp className={totalReturn >= 0 ? "text-success" : "text-danger"} />}
                            trend={totalReturn >= 0 ? 'up' : 'down'}
                        />
                        <MetricCard
                            label="Sharpe Ratio (Est.)"
                            value="1.85"
                            subValue="Target > 1.5"
                            icon={<Activity className="text-accent" />}
                        />
                        <MetricCard
                            label="Active Positions"
                            value={portfolio?.holdings.length.toString() ?? '0'}
                            subValue="Stocks"
                            icon={<PieChart className="text-primary" />}
                        />
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                        {/* Signals Section */}
                        <div className="lg:col-span-2 space-y-6">
                            <div className="bg-surface rounded-xl p-6 border border-white/5 shadow-2xl">
                                <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                                    <Activity size={20} className="text-accent" />
                                    Today's Signals
                                </h2>
                                <div className="overflow-x-auto">
                                    <table className="w-full text-left border-collapse">
                                        <thead>
                                            <tr className="text-muted text-sm border-b border-white/5">
                                                <th className="py-3 px-4">Ticker</th>
                                                <th className="py-3 px-4">Price</th>
                                                <th className="py-3 px-4">Signal</th>
                                                <th className="py-3 px-4">Action</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {signals.length === 0 ? (
                                                <tr><td colSpan={4} className="py-8 text-center text-muted">No signals generated for today.</td></tr>
                                            ) : (
                                                signals.map((s, i) => (
                                                    <tr key={i} className="hover:bg-white/5 transition border-b border-white/5 last:border-0">
                                                        <td className="py-3 px-4 font-medium">{s.ticker.replace('.NS', '')}</td>
                                                        <td className="py-3 px-4">₹{s.price}</td>
                                                        <td className="py-3 px-4">
                                                            <span className={`px-2 py-1 rounded text-xs font-bold ${s.signal === 'BUY' ? 'bg-success/20 text-success' : 'bg-danger/20 text-danger'
                                                                }`}>
                                                                {s.signal}
                                                            </span>
                                                        </td>
                                                        <td className="py-3 px-4">
                                                            <button
                                                                onClick={() => handleTrade(s)}
                                                                disabled={tradeProcessing === s.ticker}
                                                                className={`px-3 py-1 rounded text-sm font-medium transition ${s.signal === 'BUY'
                                                                    ? 'bg-primary hover:bg-blue-600 text-white'
                                                                    : 'bg-white/10 hover:bg-white/20 text-white'
                                                                    }`}
                                                            >
                                                                {tradeProcessing === s.ticker ? '...' : (s.signal === 'BUY' ? 'Execute Buy' : 'Execute Sell')}
                                                            </button>
                                                        </td>
                                                    </tr>
                                                ))
                                            )}
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>

                        {/* Portfolio Side Panel */}
                        <div className="lg:col-span-1 space-y-6">
                            <div className="bg-surface rounded-xl p-6 border border-white/5 shadow-2xl">
                                <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                                    <PieChart size={20} className="text-primary" />
                                    Current Holdings
                                </h2>
                                <div className="space-y-3">
                                    {portfolio?.holdings.length === 0 ? (
                                        <p className="text-muted text-sm">No active holdings.</p>
                                    ) : (
                                        portfolio?.holdings.map((h, i) => (
                                            <div key={i} className="flex justify-between items-center p-3 rounded bg-background/50">
                                                <div>
                                                    <div className="font-bold text-sm">{h.ticker.replace('.NS', '')}</div>
                                                    <div className="text-xs text-muted">{h.quantity} units @ ₹{h.avg_price.toFixed(1)}</div>
                                                </div>
                                                <div className="text-right">
                                                    <div className="font-medium text-sm">₹{h.market_value.toLocaleString()}</div>
                                                    {/* <div className="text-xs text-success">+0.0%</div> */}
                                                </div>
                                            </div>
                                        ))
                                    )}
                                </div>
                            </div>
                        </div>
                    </div>
                </>
            ) : (
                <BacktestView />
            )}
        </div>
    );
};

const MetricCard = ({ label, value, subValue, icon, trend }: any) => (
    <div className="bg-surface p-5 rounded-xl border border-white/5 shadow-lg hover:border-white/10 transition">
        <div className="flex justify-between items-start mb-2">
            <span className="text-muted text-sm">{label}</span>
            <div className="p-2 bg-background rounded-lg">{icon}</div>
        </div>
        <div className="text-2xl font-bold mb-1">{value}</div>
        <div className="flex items-center gap-2 text-xs">
            {trend && (
                trend === 'up'
                    ? <ArrowUpRight size={14} className="text-success" />
                    : <ArrowDownRight size={14} className="text-danger" />
            )}
            <span className="text-muted">{subValue}</span>
        </div>
    </div>
);

export default Dashboard;
