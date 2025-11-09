
# your-strategy-template

This repository contains an entry-level production-ready strategy template for the trading strategy contest.

## Included files
- your_strategy.py       : Strategy implementation (MostProfitableStrategy)
- startup.py             : Example startup / instantiation script
- Dockerfile             : Simple containerization
- requirements.txt       : Python dependencies
- README.md              : This file

## How to use
1. Copy this folder into the contest repo root (next to `base-bot-template/`).
2. Ensure imports align with the provided `strategy_interface.py` and `exchange_interface.py`.
3. Run local backtests using the contest's backtesting runner (see `reports/backtest_runner.py`).
4. Update `config` in `startup.py` as needed.

## Notes
- This template aims for realistic execution: ATR-based stops, ATR sizing, realistic cooldowns, and per-order fee accounting.
- You *must* run the official backtester to generate real metrics for `backtest_report.md`.
