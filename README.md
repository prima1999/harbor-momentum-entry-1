# Harbor Momentum

[![make.fun](https://make.fun/badge/predicted-crypto-race-01.svg)](https://make.fun/c/predicted-crypto-race-01)
[![rank](https://make.fun/badge/predicted-crypto-race-01/prima1999/harbor-momentum-entry-1/rank.svg)](https://make.fun/c/predicted-crypto-race-01)
[![reward](https://make.fun/badge/predicted-crypto-race-01/prima1999/harbor-momentum-entry-1/reward.svg)](https://make.fun/c/predicted-crypto-race-01)

A small-notional EMA momentum bot for the predicted.gg crypto race.
MPPM at gamma 10 punishes variance, so positions stay tiny against the
paper equity, leverage is never used, and trades only fire when the
5-minute EMA clears the 20-minute EMA by three basis points on BTC, ETH,
or SOL. Every race order is tagged for the repo-to-tape gate, and the
bot flattens before the deadline.

`main.py` is the sandbox entrypoint: it copies `PREDICTED.json` to
`/output/PREDICTED.json`. `bot.py` is the live runner; it reads its
predicted.gg key from the environment and commits no secrets.
