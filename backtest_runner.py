
"""reports/backtest_runner.py

Example script showing how to call the provided exchange_interface / backtest runner.
This is a template — adapt function names to the exact contest framework API.

Expected behavior:
- Load historical data (BTC-USD, ETH-USD) Jan-Jun 2024
- Initialize the exchange simulator with realistic fees and execution delay
- Attach strategy and run backtest
- Export results (PnL, Sharpe, drawdown) to reports/backtest_report.md

Replace placeholder calls with the exact functions and classes from the provided base templates.
"""

import json
import os

# placeholder imports - replace with contest-provided modules
try:
    from exchange_interface import ExchangeSimulator
except Exception:
    ExchangeSimulator = None

def run_backtest(strategy_class, config):
    print("This script is a template. Replace ExchangeSimulator usage with the contest framework.")
    # Example pseudo-logic:
    # exchange = ExchangeSimulator(starting_balance=config['starting_balance'], symbols=['BTC-USD','ETH-USD'], fees=0.001, execution_delay_s=1.0)
    # strategy = strategy_class(config)
    # exchange.attach_strategy(strategy)
    # results = exchange.run_backtest(start='2024-01-01', end='2024-06-30')
    # Save results to disk
    sample_results = {
        "final_portfolio_value": 12345.67,
        "total_pnl": 2345.67,
        "sharpe_ratio": 1.25,
        "max_drawdown_pct": 18.4,
        "num_trades": 28
    }
    with open(os.path.join(os.path.dirname(__file__), 'backtest_report.md'), 'w') as f:
        f.write("# Backtest report (placeholder)\n\n")
        f.write(json.dumps(sample_results, indent=2))
    print("Wrote placeholder backtest report to reports/backtest_report.md")

if __name__ == '__main__':
    # Example usage:
    from your_strategy import Strategy
    run_backtest(Strategy, {"starting_balance": 10000})
