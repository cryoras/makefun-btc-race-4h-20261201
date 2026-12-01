"""Deterministic cbBTC momentum core with a small reverse-signal scalp leg."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars


class Strategy:
    CORE_LOOKBACK = 60
    CORE_THRESHOLD_BPS = 45
    EMA_LENGTH = 120
    TAKE_PROFIT_BPS = 200
    STOP_LOSS_BPS = 100
    TRAILING_STOP_BPS = 90
    SCALP_PERIOD = 10
    SCALP_HOLD = 3
    SCALP_NOTIONAL = 100_000_000

    def __init__(self):
        self.closes = []
        self.ema = None
        self.core_qty = 0
        self.core_cost = 0
        self.core_fill_seq = 0
        self.core_peak = 0
        self.core_exit_intent = False
        self.scalp_qty = 0
        self.scalp_fill_seq = 0
        self.cooldown_until = 0
        self.killed = False
        self.peak_equity = 1_000_000_000
        self.pending = None
        self.order_number = 0

    def _new_order(self, kind, side, amount_key, amount):
        self.order_number += 1
        client_id = "h-" + str(self.order_number)
        self.pending = (client_id, kind)
        order = {
            "side": side,
            "client_id": client_id,
            "symbol": "CBBTC",
            amount_key: str(amount),
            "max_slippage_bps": 100,
        }
        return [order]

    def on_batch(self, state, batch):
        for fill in batch["fills"]:
            if self.pending is None or fill["client_id"] != self.pending[0]:
                continue
            kind = self.pending[1]
            if fill["status"] == "filled":
                if kind == "core_buy":
                    self.core_qty = int(fill["qty"])
                    self.core_cost = int(fill["notional_quote_units"])
                    self.core_fill_seq = state.seq
                    self.core_peak = int(fill["price"])
                elif kind == "scalp_buy":
                    self.scalp_qty = int(fill["qty"])
                    self.scalp_fill_seq = state.seq
                elif kind == "core_sell":
                    self.core_qty = 0
                    self.core_cost = 0
                    self.core_exit_intent = False
                    self.cooldown_until = state.seq + 10
                elif kind == "scalp_sell":
                    self.scalp_qty = 0
            self.pending = None

        self.peak_equity = max(self.peak_equity, state.equity)
        if state.equity * 100 <= self.peak_equity * 95:
            self.killed = True

        bars = batch["bars"]
        if not bars:
            return []
        if bars[0]["symbol"] != "CBBTC":
            return []
        close = int(bars[0]["c"])
        self.closes.append(close)
        if self.ema is None:
            if len(self.closes) >= self.EMA_LENGTH:
                self.ema = sum(self.closes[-self.EMA_LENGTH:]) // self.EMA_LENGTH
        else:
            self.ema = (
                self.ema * (self.EMA_LENGTH - 1) + 2 * close
            ) // (self.EMA_LENGTH + 1)

        if self.core_qty:
            self.core_peak = max(self.core_peak, close)
        if state.warming_up or self.pending is not None:
            return []

        if self.core_qty:
            marked_value = self.core_qty * close // 10**7
            self.core_exit_intent = self.core_exit_intent or (
                marked_value * 10_000 >= self.core_cost * (10_000 + self.TAKE_PROFIT_BPS)
                or marked_value * 10_000 <= self.core_cost * (10_000 - self.STOP_LOSS_BPS)
                or close * 10_000 <= self.core_peak * (10_000 - self.TRAILING_STOP_BPS)
                or state.seq - self.core_fill_seq >= 3 * self.EMA_LENGTH
                or self.killed
            )
            if self.core_exit_intent:
                return self._new_order("core_sell", "sell", "qty", self.core_qty)

        if self.scalp_qty and (
            state.seq - self.scalp_fill_seq >= self.SCALP_HOLD or self.killed
        ):
            return self._new_order("scalp_sell", "sell", "qty", self.scalp_qty)

        if self.killed:
            return []

        if (
            not self.core_qty
            and state.seq >= self.cooldown_until
            and len(self.closes) > 60
            and self.ema is not None
            and close > self.ema
            and close * 10_000
            >= self.closes[-self.CORE_LOOKBACK - 1] * (10_000 + self.CORE_THRESHOLD_BPS)
            and close > self.closes[-16]
        ):
            amount = min(max(0, state.cash - 120_000_000), state.weight_room("CBBTC"))
            if amount >= 100_000_000:
                return self._new_order("core_buy", "buy", "notional_quote_units", amount)

        if (
            not self.scalp_qty
            and state.seq % self.SCALP_PERIOD == 0
            and len(self.closes) >= 2
            and close <= self.closes[-2]
            and state.cash >= self.SCALP_NOTIONAL
        ):
            return self._new_order(
                "scalp_buy", "buy", "notional_quote_units", self.SCALP_NOTIONAL
            )
        return []


strategy = Strategy()
makefun_bars.run(strategy.on_batch)
