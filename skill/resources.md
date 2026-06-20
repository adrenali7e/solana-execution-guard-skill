# Resources & Configuration

## Data sources (all public, read-only)
- Executable quotes: Jupiter lite API (`lite-api.jup.ag`), per-venue via the `dexes` filter.
- Pool/venue discovery + headline TVL: Dexscreener token API.
- SOL price: pump.fun sol-price (fallback: Jupiter SOL->USDC).

## Environment
- `RPC_URL` (optional) - a Solana RPC for on-chain reads. Falls back to a public
  endpoint. **Never hardcode keys; read from env.** Store secrets in a local `.env`,
  never in the repo.

## Rate limits
Jupiter lite is rate-limited; the scripts pause ~0.6s between calls. For heavy use,
add your own provider key/endpoint.

## Venue labels (Jupiter `dexes`)
`Pump.fun Amm` (PumpSwap), `Meteora DLMM`, `Raydium`, `Orca`.

## Known limitation (v1)
`check_execution.py` assumes 6-decimal base tokens (the pump.fun standard) when
converting to a per-token USD price. For arbitrary tokens, read on-chain mint decimals
first. `detect_trap.py` is decimal-independent (it works in quote-currency terms).
