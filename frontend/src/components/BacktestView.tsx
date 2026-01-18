import React, { useState } from 'react';
import { runBacktest } from '../api';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';
import { Play, TrendingUp, AlertTriangle, ArrowDown } from 'lucide-react';

const BacktestView: React.FC = () => {
    const [startDate, setStartDate] = useState('2024-01-01');
    const [initialCapital, setInitialCapital] = useState(100000);
    const [strategy, setStrategy] = useState('bollinger');
    const [loading, setLoading] = useState(false);
    const [results, setResults] = useState<any>(null);

    const handleRunBacktest = async () => {
        setLoading(true);
        setResults(null);
        try {
            const res = await runBacktest(startDate, initialCapital, strategy);
            setResults(res);
        } catch (e) {
            console.error(e);
            alert("Backtest failed. Check console.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            {/* Control Panel */}
            <div className="bg-surface rounded-xl p-6 border border-white/5 shadow-2xl">
                <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                    <TrendingUp size={20} className="text-primary" />
                    Backtest Configuration
                </h2>
                <div className="flex flex-wrap gap-4 items-end">
                    <div className="flex flex-col gap-2">
                        <label className="text-xs text-muted">Start Date</label>
                        <input
                            type="date"
                            value={startDate}
                            onChange={(e) => setStartDate(e.target.value)}
                            className="bg-background border border-muted/20 rounded px-4 py-2 text-sm focus:outline-none focus:border-primary"
                        />
                    </div>
                    <div className="flex flex-col gap-2">
                        <label className="text-xs text-muted">Initial Capital</label>
                        <input
                            type="number"
                            value={initialCapital}
                            onChange={(e) => setInitialCapital(Number(e.target.value))}
                            className="bg-background border border-muted/20 rounded px-4 py-2 text-sm focus:outline-none focus:border-primary"
                        />
                    </div>
                    <div className="flex flex-col gap-2">
                        <label className="text-xs text-muted">Strategy</label>
                        <select
                            value={strategy}
                            onChange={(e) => setStrategy(e.target.value)}
                            className="bg-background border border-muted/20 rounded px-4 py-2 text-sm focus:outline-none focus:border-primary min-w-[150px]"
                        >
                            <option value="bollinger">Bollinger Breakout</option>
                            <option value="supertrend">Supertrend (Daily)</option>
                        </select>
                    </div>
                    <button
                        onClick={handleRunBacktest}
                        disabled={loading}
                        className="bg-primary hover:bg-blue-600 text-white px-6 py-2 rounded-lg transition font-medium flex items-center gap-2 disabled:opacity-50"
                    >
                        {loading ? <span className="animate-spin">⏳</span> : <Play size={16} />}
                        {loading ? 'Simulating...' : 'Run Simulation'}
                    </button>
                </div>
            </div>

            {results && (
                <>
                    {/* Metrics Grid */}
                    <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                        <div className="bg-surface p-5 rounded-xl border border-white/5 shadow-lg">
                            <span className="text-muted text-sm block mb-1">Total Return</span>
                            <span className={`text-2xl font-bold ${results.metrics.total_return >= 0 ? 'text-success' : 'text-danger'}`}>
                                {results.metrics.total_return}%
                            </span>
                        </div>
                        <div className="bg-surface p-5 rounded-xl border border-white/5 shadow-lg">
                            <span className="text-muted text-sm block mb-1">Final Equity</span>
                            <span className="text-2xl font-bold">₹{results.metrics.final_equity.toLocaleString()}</span>
                        </div>
                        <div className="bg-surface p-5 rounded-xl border border-white/5 shadow-lg">
                            <span className="text-muted text-sm block mb-1">Max Drawdown</span>
                            <span className="text-2xl font-bold text-danger">{results.metrics.max_drawdown}%</span>
                        </div>
                        <div className="bg-surface p-5 rounded-xl border border-white/5 shadow-lg">
                            <span className="text-muted text-sm block mb-1">Sharpe Ratio</span>
                            <span className="text-2xl font-bold text-accent">{results.metrics.sharpe_ratio}</span>
                        </div>
                    </div>

                    {/* Charts */}
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                        <div className="bg-surface p-6 rounded-xl border border-white/5 shadow-lg">
                            <h3 className="text-lg font-semibold mb-6">Equity Curve</h3>
                            <div className="h-[300px] w-full">
                                <ResponsiveContainer width="100%" height="100%">
                                    <AreaChart data={results.curve}>
                                        <defs>
                                            <linearGradient id="colorEquity" x1="0" y1="0" x2="0" y2="1">
                                                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                                                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                                            </linearGradient>
                                        </defs>
                                        <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" />
                                        <XAxis dataKey="date" stroke="#ffffff50" fontSize={12} tickFormatter={(str) => str.substring(5)} />
                                        <YAxis stroke="#ffffff50" fontSize={12} />
                                        <Tooltip
                                            contentStyle={{ backgroundColor: '#1e1e1e', borderColor: '#ffffff20' }}
                                            itemStyle={{ color: '#fff' }}
                                        />
                                        <Area
                                            type="monotone"
                                            dataKey="equity"
                                            stroke="#3b82f6"
                                            fillOpacity={1}
                                            fill="url(#colorEquity)"
                                            strokeWidth={2}
                                        />
                                    </AreaChart>
                                </ResponsiveContainer>
                            </div>
                        </div>

                        <div className="bg-surface p-6 rounded-xl border border-white/5 shadow-lg">
                            <h3 className="text-lg font-semibold mb-6 text-danger">Drawdown</h3>
                            <div className="h-[300px] w-full">
                                <ResponsiveContainer width="100%" height="100%">
                                    <LineChart data={results.curve}>
                                        <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" />
                                        <XAxis dataKey="date" stroke="#ffffff50" fontSize={12} tickFormatter={(str) => str.substring(5)} />
                                        <YAxis stroke="#ffffff50" fontSize={12} />
                                        <Tooltip
                                            contentStyle={{ backgroundColor: '#1e1e1e', borderColor: '#ffffff20' }}
                                            itemStyle={{ color: '#fff' }}
                                        />
                                        <Line
                                            type="step"
                                            dataKey="drawdown"
                                            stroke="#ef4444"
                                            strokeWidth={2}
                                            dot={false}
                                        />
                                    </LineChart>
                                </ResponsiveContainer>
                            </div>
                        </div>
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                        {/* Trade History */}
                        <div className="lg:col-span-2 bg-surface rounded-xl p-6 border border-white/5 shadow-2xl">
                            <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                                <TrendingUp size={20} className="text-primary" />
                                Trade History
                            </h2>
                            <div className="max-h-[400px] overflow-y-auto">
                                <table className="w-full text-left border-collapse">
                                    <thead className="sticky top-0 bg-surface">
                                        <tr className="text-muted text-sm border-b border-white/5">
                                            <th className="py-3 px-4">Date</th>
                                            <th className="py-3 px-4">Ticker</th>
                                            <th className="py-3 px-4">Action</th>
                                            <th className="py-3 px-4">Price</th>
                                            <th className="py-3 px-4">Qty</th>
                                            <th className="py-3 px-4">Value</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {results.trades?.map((t: any, i: number) => (
                                            <tr key={i} className="hover:bg-white/5 transition border-b border-white/5 last:border-0 border-l-2 border-l-transparent hover:border-l-primary">
                                                <td className="py-3 px-4 text-xs text-muted">{t.date}</td>
                                                <td className="py-3 px-4 font-medium">{t.ticker.replace('.NS', '')}</td>
                                                <td className="py-3 px-4">
                                                    <span className={`px-2 py-1 rounded text-xs font-bold ${t.action === 'BUY' ? 'bg-success/20 text-success' : 'bg-danger/20 text-danger'}`}>
                                                        {t.action}
                                                    </span>
                                                </td>
                                                <td className="py-3 px-4">₹{t.price}</td>
                                                <td className="py-3 px-4">{t.quantity}</td>
                                                <td className="py-3 px-4">₹{t.value.toLocaleString()}</td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>

                        {/* Final Holdings */}
                        <div className="lg:col-span-1 bg-surface rounded-xl p-6 border border-white/5 shadow-2xl">
                            <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                                <AlertTriangle size={20} className="text-accent" />
                                Final Holdings
                            </h2>
                            <div className="space-y-3">
                                {results.holdings?.length === 0 ? (
                                    <p className="text-muted text-sm">No positions held at end of simulation.</p>
                                ) : (
                                    results.holdings?.map((h: any, i: number) => (
                                        <div key={i} className="flex justify-between items-center p-3 rounded bg-background/50">
                                            <div>
                                                <div className="font-bold text-sm">{h.ticker.replace('.NS', '')}</div>
                                                <div className="text-xs text-muted">{h.quantity} units</div>
                                            </div>
                                            <div className="text-right">
                                                <div className="font-medium text-sm">₹{h.value.toLocaleString()}</div>
                                                <div className="text-xs text-muted">@ ₹{h.price}</div>
                                            </div>
                                        </div>
                                    ))
                                )}
                            </div>
                        </div>
                    </div>
                </>
            )}
        </div>
    );
};

export default BacktestView;
