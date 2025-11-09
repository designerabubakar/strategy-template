
"""your_strategy.py

Example strategy implementing a robust, realistic trading logic for the contest.
This file defines MostProfitableStrategy that inherits from BaseStrategy.
NOTE: This template follows expected method names and structure commonly used in
the provided framework. You may need to adapt imports/names to your provided
base-bot-template (e.g., exact BaseStrategy class path, Signal class, etc.).
"""

from typing import Dict, Any
import numpy as np
import pandas as pd

# Framework imports - adapt paths if necessary
try:
    from strategy_interface import BaseStrategy, Signal
except Exception:
    # Fallback: define minimal BaseStrategy/Signal placeholders to allow linting/editing.
    class Signal:
        def __init__(self, symbol, side, size, price=None):
            self.symbol = symbol
            self.side = side
            self.size = size
            self.price = price

    class BaseStrategy:
        def __init__(self, config: Dict[str, Any]):
            pass

# Indicator helpers (pure-python, no external indicator dependency)
def ema(series: pd.Series, length: int) -> pd.Series:
    return series.ewm(span=length, adjust=False).mean()

def atr(high: pd.Series, low: pd.Series, close: pd.Series, length: int=14) -> pd.Series:
    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr.rolling(length, min_periods=1).mean()

def rsi(series: pd.Series, length: int=14) -> pd.Series:
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    ma_up = up.ewm(com=length-1, adjust=False).mean()
    ma_down = down.ewm(com=length-1, adjust=False).mean()
    rs = ma_up / (ma_down.replace(0, 1e-9))
    return 100 - (100 / (1 + rs))

class MostProfitableStrategy(BaseStrategy):
    """Momentum + volatility-adaptive sizing strategy.

    Core ideas:
    - Use EMA(50) to identify trend (only take long trades when price > EMA50).
    - Use RSI(14) to avoid overbought entries; prefer RSI between 40-65 for entries.
    - Use ATR(14) to set stop-loss and position sizing: risk a fixed percent of equity per trade.
    - Trade both BTC-USD and ETH-USD (if available) to increase trade count.
    - Use time-based throttles and cooldowns to ensure realistic trade frequency and execution delays.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # configurable params
        self.risk_per_trade = float(config.get("risk_per_trade", 0.01))  # 1% of equity
        self.ema_len = int(config.get("ema_len", 50))
        self.rsi_len = int(config.get("rsi_len", 14))
        self.atr_len = int(config.get("atr_len", 14))
        self.min_trade_usd = float(config.get("min_trade_usd", 50))
        self.cooldown_bars = int(config.get("cooldown_bars", 4))
        self.max_position_pct = float(config.get("max_position_pct", 0.40))  # max 40% equity per instrument

        # runtime state
        self.equity = float(config.get("starting_balance", 10000))
        self.positions = {}  # symbol -> dict(size, entry_price, stop)
        self.cooldowns = {}  # symbol -> bars remaining

    def on_start(self, exchange):
        """Called once at strategy start. Exchange object provided by framework."""
        # Request historical data warmup if framework supports it.
        # Otherwise, the indicators are calculated dynamically in on_bar.
        pass

    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df['ema50'] = ema(df['close'], self.ema_len)
        df['atr'] = atr(df['high'], df['low'], df['close'], self.atr_len)
        df['rsi'] = rsi(df['close'], self.rsi_len)
        df['mom'] = df['close'].pct_change(5)  # 5-bar momentum
        return df

    def size_from_risk(self, symbol: str, price: float, stop_distance: float) -> float:
        """Compute contract size (USD) such that risk per trade ~= risk_per_trade * equity.
        stop_distance is absolute USD per unit (for USD-denominated asset like BTC-USD).
        Returns number of USD to allocate (not contracts) — framework may expect qty or USD notional.
        """
        risk_amount = self.risk_per_trade * self.equity
        if stop_distance <= 0:
            return 0.0
        usd_notional = risk_amount / stop_distance  # crude conversion; adapt to framework quantity model
        # cap by max position fraction of equity
        usd_notional = min(usd_notional, self.max_position_pct * self.equity)
        if usd_notional < self.min_trade_usd:
            return 0.0
        return usd_notional

    def on_bar(self, symbol: str, bar: Dict[str, Any], historical_df: pd.DataFrame, send_signal):
        """Main per-bar handler.

        Parameters (typical):
        - symbol: str, 'BTC-USD' or 'ETH-USD'
        - bar: dict with keys ['open','high','low','close','volume','timestamp']
        - historical_df: pd.DataFrame with columns high, low, close, open, volume, index=time
        - send_signal: callable to emit Signal objects to the framework
        """
        # reduce cooldown counters
        self.cooldowns[symbol] = max(0, self.cooldowns.get(symbol, 0) - 1)

        df = self.calculate_indicators(historical_df)
        latest = df.iloc[-1]

        price = float(bar['close'])
        ema50 = float(latest['ema50'])
        atrv = float(latest['atr'])
        rsi_v = float(latest['rsi'])
        mom = float(latest['mom'] if not np.isnan(latest['mom']) else 0.0)

        # If we already have an active position, manage it
        pos = self.positions.get(symbol)
        if pos:
            # trailing stop: move stop to entry + 1.0*atr if price advances
            new_stop = price - 2.0 * atrv
            if new_stop > pos['stop']:
                pos['stop'] = new_stop

            # exit rules: price below stop or RSI above 80 (exhaustion) or negative momentum
            if price <= pos['stop'] or rsi_v > 80 or mom < 0:
                # close position entirely
                send_signal(Signal(symbol=symbol, side='sell', size=pos['size'], price=price))
                # update equity using crude realized PnL (framework will actually apply fills)
                pnl = (price - pos['entry_price']) * pos['size']
                self.equity += pnl
                self.positions.pop(symbol, None)
                # set cooldown to avoid immediate re-entry
                self.cooldowns[symbol] = self.cooldown_bars
            return

        # Entry conditions for long:
        # - price above EMA(50)
        # - RSI not overbought (40 < RSI < 65)
        # - positive 5-bar momentum
        # - not in cooldown
        if price > ema50 and 40 < rsi_v < 65 and mom > 0 and self.cooldowns.get(symbol, 0) == 0:
            stop_distance = 2.0 * atrv  # place stop 2 ATR below entry
            usd_size = self.size_from_risk(symbol, price, stop_distance)
            if usd_size >= self.min_trade_usd:
                # convert USD notional to instrument size (for e.g., BTC: qty = usd / price)
                qty = usd_size / price
                # send buy signal
                send_signal(Signal(symbol=symbol, side='buy', size=qty, price=price))
                # record expected position (framework will confirm on order fill)
                self.positions[symbol] = {
                    'size': qty,
                    'entry_price': price,
                    'stop': price - stop_distance
                }
                # small cooldown to avoid overtrading
                self.cooldowns[symbol] = self.cooldown_bars

    def on_order_filled(self, order_event: Dict[str, Any]):
        """Handle order fills, update internal accounting if the framework doesn't provide it automatically."""
        # Example order_event keys: {'symbol','side','size','price','filled_value','fee'}
        symbol = order_event.get('symbol')
        side = order_event.get('side')
        size = float(order_event.get('size', 0))
        price = float(order_event.get('price', 0))
        fee = float(order_event.get('fee', 0))
        # update equity by accounting fee (real frameworks do this)
        self.equity -= fee

    def on_stop(self):
        """Called at the end of backtest / shutdown."""
        # Could export internal diagnostics or logs here.
        pass

# simple export
Strategy = MostProfitableStrategy
