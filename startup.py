
# startup.py
# Example startup script that creates and registers the strategy with the framework.
# Adapt to your framework's actual startup mechanism (entrypoint, config loader, etc.)
import json
from your_strategy import Strategy

DEFAULT_CONFIG = {
    "risk_per_trade": 0.01,
    "ema_len": 50,
    "rsi_len": 14,
    "atr_len": 14,
    "min_trade_usd": 50,
    "cooldown_bars": 4,
    "max_position_pct": 0.40,
    "starting_balance": 10000
}

def main():
    config = DEFAULT_CONFIG
    strategy = Strategy(config)
    # frameworks usually expect you to attach strategy to the runner here.
    print("Strategy instantiated with config:", json.dumps(config, indent=2))
    # placeholder for real framework bootstrap
    # e.g., framework.run(strategy, exchange_config=...)
    return strategy

if __name__ == '__main__':
    main()
