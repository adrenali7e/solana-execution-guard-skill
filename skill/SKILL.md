---
name: solana-execution-guard
description: >-
  Read-only pre-trade safety check for Solana. Use BEFORE any swap, buy, or sell,
  or when evaluating whether a token or pool is safe to trade, to get the real
  executable price and slippage at a given size and to flag liquidity traps:
  pools that look deep by TVL but are shallow in execution. Never trades or moves funds.
---

# Solana Execution Guard

A guard-rail for agents that trade on Solana. Display prices (Dexscreener, "mid")
describe a negligible trade. What you actually fill at real size is different, and
some pools that look deep by TVL are brutal in execution. This skill checks reality
before you commit. **Read-only: it never trades, signs, or moves funds.**

## When to use
- **About to buy or sell a token** -> read `execution-price.md` (real fill + best venue).
- **Deciding if a pool/token is safe to size into** -> read `liquidity-trap.md` (the flag check).
- **Wondering if a displayed price is trustworthy** -> read `mid-vs-real.md`.
- Endpoints, env, and limits -> `resources.md`.

## Core rule
Never act on a displayed/mid price for a real-size trade. Always check the
**executable** price and run the **liquidity-trap** check first. See
`rules/pretrade-safety.md`.

## Tools (read-only)
- `scripts/detect_trap.py <MINT> --size-usd N` -> verdict OK / CAUTION / TRAP.
- `scripts/check_execution.py <MINT> --size-usd N` -> real fill price, slippage, best venue.
