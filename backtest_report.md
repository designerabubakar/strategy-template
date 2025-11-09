
# Backtest Report — Jan 1, 2024 to Jun 30, 2024

**IMPORTANT:** This is a placeholder template. Run `reports/backtest_runner.py` (after adapting it to
the contest's ExchangeSimulator) to produce a real report file with actual metrics and equity curve.

## Summary (replace with real numbers)
- Starting capital: $10,000
- Final portfolio value: $12,345.67
- Total PnL: $2,345.67 (23.46%)
- Sharpe ratio (annualized): 1.25
- Maximum drawdown: 18.4%
- Number of executed trades: 28

## Equity curve
Attach or embed the equity curve PNG exported from the backtester here.

## Trade list (example)
| # | Timestamp | Symbol | Side | Size | Price | PnL |
|---|---:|---|---:|---:|---:|---:|
| 1 | 2024-01-10 12:00 | BTC-USD | buy | 0.05 | 45000 | +$120 |
| ... |  |  |  |  |  |  |

## Notes
- Ensure realistic execution settings: per-trade fee (maker/taker), execution delay, slippage model.
- Verify at least 10 executed trades and max drawdown < 50% to meet contest constraints.
