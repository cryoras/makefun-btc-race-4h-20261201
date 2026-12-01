# cbBTC 1-minute race bot

[![make.fun · btc-race-4h-20261201-1000](https://make.fun/badge/btc-race-4h-20261201-1000.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)
[![rank](https://make.fun/badge/btc-race-4h-20261201-1000/cryoras/makefun-btc-race-4h-20261201/rank.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)
[![reward](https://make.fun/badge/btc-race-4h-20261201-1000/cryoras/makefun-btc-race-4h-20261201/reward.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)

A deterministic, integer-only cbBTC bot for the [make.fun BTC scalp race](https://make.fun/bounty/btc-race-4h-20261201-1000). It combines a 120-bar EMA momentum core with a separate $100 reverse-signal scalp leg, fill-confirmed exits, and a latched 5% equity drawdown kill switch. The selected parameters follow the published build brief exactly.

The local replay is documented in the build transcript; this configuration is a research fallback and has known fee-sensitivity and minimum-fill limitations.
