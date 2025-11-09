# Trade Logic Explanation

## Strategy name
**Momentum-Volatility Adaptive (MVA) Strategy — "MostProfitableStrategy"**

## Core hypothesis
The best risk-adjusted returns for BTC-USD and ETH-USD in the Jan–Jun 2024 window can be achieved
by combining medium-term trend filtering (EMA50) with momentum confirmation and volatility-adaptive sizing:
- Trade in the direction of the medium-term trend (only go long when price > EMA50).
- Use momentum (5-bar return) to confirm entry, reducing mean-reversion whipsaws.
- Use RSI to avoid entering near local overbought extremes (enter when RSI in a neutral band).
- Size positions using ATR-derived stop distance so that each trade risks a fixed fraction of equity (default 1%).
  This causes larger position sizes during low volatility and smaller sizes during high volatility.
- Use ATR-based stops (2 * ATR) and a trailing stop to protect gains.

## Risk management
- Fixed fractional risk per trade (configurable; set to 1% by default).
- Position size capped at a fraction of equity (max_position_pct default 40%) to avoid over-concentration.
- Cooldown between trades per symbol to reduce overtrading on noisy bars.
- Fees and execution delay must be handled by the exchange simulator to ensure realistic results.

## Entry rules (long only)
1. Price > EMA(50)
2. RSI(14) between 40 and 65
3. 5-bar momentum > 0 (positive recent return)
4. Symbol not in cooldown
5. Calculated USD notional >= minimum trade USD

## Exit rules
- Primary exit: price hits stop (entry_price - 2*ATR)
- Secondary exits:
  - RSI > 80 (momentum exhaustion)
  - Momentum turns negative
- Trailing stop: move stop up with price advances (1.5–2 ATR behind)

## Why this approach?
- EMA50 filters long-term noise; focusing on trend reduces the number of losing mean-reversion trades.
- ATR-based sizing and stops make the strategy volatility-aware and prevent outsized drawdowns.
- Fixed fractional risk and max position caps ensure drawdown control and contest compliance.

## Implementation notes
- The strategy template uses only pandas/numpy for indicators so it is easily portable.
- You must integrate this strategy class with the contest's `exchange_interface.py` and `strategy_interface.py`.
- When running live/backtest, configure realistic fees and execution_delay in the ExchangeSimulator.

## Submission checklist
- Include this `trade_logic_explanation.md` as a PDF when submitting.
- In your submission message include your GitHub account link (required by contest).