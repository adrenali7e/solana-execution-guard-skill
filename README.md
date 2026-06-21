# Solana Execution Guard

**A read-only pre-trade safety skill for Solana coding agents.** Before your agent buys
or sells, it checks what you would *actually* fill, and flags pools that look deep by TVL
but are shallow in execution.

> It never trades, signs, or moves funds. It only tells the truth about a trade *before* you make it.

## The problem

Every Solana price UI shows a **mid price**: the price of an infinitely small trade.
Agents and bots reason about that number and get burned:

- At real size, your own order moves the pool. You fill **worse** than the screen says.
- Some pools show six-figure TVL but keep almost no liquidity at the live price. A normal
  trade walks off a cliff and pays 10-25% slippage. The headline hid it.

Solana has great routers and data APIs, but nothing packages **execution reality +
liquidity-trap detection** as a guard-rail an agent can call *before* it acts.

## What it does

Two read-only tools. Zero dependencies (Python stdlib only).

### `detect_trap.py` -- liquidity-trap detector
Ignores headline TVL. Measures the **real in-venue round-trip cost** at a test size and
returns a verdict:

```
$ python skill/scripts/detect_trap.py <TOKEN_MINT> --size-usd 200
{ "verdict": "TRAP", "flag": "RED",
  "note": "At $200, in-venue round-trip costs 17.1% -- deep by TVL, brutal in execution." }
```

`OK` depth is real - `CAUTION` small size only - `TRAP` do not size up here.

### `check_execution.py` -- real executable price
Per-venue executable price (impact included), slippage vs the displayed mid, and the best
venue to fill:

```
$ python skill/scripts/check_execution.py <TOKEN_MINT> --size-usd 200
{ "best_venue_to_buy": "pumpswap", "token_decimals": 6, "venues": [ ... ] }
```

## Install

```
git clone https://github.com/adrenali7e/solana-execution-guard-skill.git
cd solana-execution-guard-skill
./install.sh          # installs to ~/.claude/skills/solana-execution-guard
```

Your agent then loads `SKILL.md` and routes automatically (see `skill/SKILL.md`).

## Guard-rails

`skill/rules/pretrade-safety.md` tells the agent to never trade on a mid price, to respect
the trap verdict, and to abort on excessive slippage.

## Honest limits

- The raw executable quote comes from Jupiter; this skill's value is the **safety synthesis**
  (trap detection + guard-rails), not inventing the quote.
- It measures **execution depth only**: not honeypots, mint/freeze authority, or rug risk.
  Pair with a token-authority check.
- Snapshots move block to block. Not financial advice.

## Config

`RPC_URL` (optional) for reading on-chain token decimals; falls back to a public endpoint.
Never hardcode keys -- read from env.

## License

MIT
