# Liquidity Trap Detection

## The problem
TVL is not depth. A concentrated-liquidity pool (Meteora DLMM, Raydium/Orca CLMM)
can show six figures of TVL while almost none of it sits at the current price, so a
normal-size trade walks straight off the liquidity and pays huge slippage. Headline
"liquidity" hides this; the agent buys into a trap.

## What this checks
`detect_trap.py` ignores the headline number and measures the **real in-venue
round-trip cost** at a test size: buy `$N`, sell it straight back on the same venue,
and see how much is lost to fees + price impact. A genuinely deep pool loses little.
A deep-by-TVL-only pool bleeds.

## Run
    python scripts/detect_trap.py <TOKEN_MINT> --size-usd 200

## Read the verdict
- **GREEN / OK** - round-trip cost below the caution threshold. Depth is real at this size.
- **YELLOW / CAUTION** - usable for small size only; cost grows fast as size grows.
- **RED / TRAP** - looks deep by TVL, brutal in execution. Do not size up here.
- `looks_deep_but_shallow: true` on a venue is the trap signature: high TVL, high real cost.

## Thresholds (tunable)
`--caution-threshold` (default 3%) and `--trap-threshold` (default 8%). Tune per use case.

## Honest limits
A clean verdict is not a safety guarantee. It measures **execution depth only**: it
does not detect honeypots, mint/freeze authority, or rug risk. Pair it with a
separate token-authority / security check.
