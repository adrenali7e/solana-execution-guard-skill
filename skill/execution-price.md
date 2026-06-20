# Real Executable Price & Slippage

## Why
The "price" on most UIs is a mid/spot price for a negligible trade. At real size your
own order moves the pool, so you fill worse. This reports the **executable** price per
venue (impact included) from live per-venue quotes, and tells you which venue actually
fills best.

## Run
    python scripts/check_execution.py <TOKEN_MINT> --size-usd 200

## Output
Per venue: headline mid, executable price, slippage vs mid, and the router's impact %.
Plus `best_venue_to_buy`.

## Honest limits
- The raw executable number comes from a router quote (Jupiter). This skill's value is
  packaging it as a pre-trade safety check alongside the trap detector, not inventing
  the quote.
- `slippage_pct_vs_mid` compares a live executable quote against Dexscreener's mid,
  which can lag a few seconds; treat it as directional. The round-trip cost in
  `detect_trap.py` is the more robust signal.
- Executable price changes block to block. This is a snapshot, not a guarantee.
