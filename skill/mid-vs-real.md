# Why the Displayed Price Lies

Three layers sit between "the price you see" and "the money you keep":

1. **Mid vs executable.** The displayed price assumes an infinitely small trade. Real
   orders move the pool; you fill worse the bigger you go.
2. **The friction floor.** Any round-trip across an AMM costs fees + impact even with
   zero spread, a built-in negative unless a real edge exceeds it.
3. **TVL vs effective depth.** Concentrated-liquidity pools can show large TVL with
   little liquidity at the live price (see `liquidity-trap.md`).

Takeaway for an agent: never reason about profit, slippage, or "spread" from a
displayed price. Measure the executable fill and the real depth first.
