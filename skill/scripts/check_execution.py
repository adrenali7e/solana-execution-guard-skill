#!/usr/bin/env python3
"""
check_execution.py -- REAL executable price + slippage for a Solana token at a given size.
Read-only. Does NOT trade. Per-venue executable quotes (Jupiter) include the impact of the
trade on each pool: the number you ACTUALLY fill, not the display "mid" price.

Usage:
    python check_execution.py <TOKEN_MINT> [--size-usd 200]

Env:
    RPC_URL (optional) -- Solana RPC for reading real token decimals. Falls back to public.
"""
import os, sys, json, time, base64, argparse, urllib.request

WSOL = "So11111111111111111111111111111111111111112"
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
JUP  = "https://lite-api.jup.ag/swap/v1/quote"
DEX  = "https://api.dexscreener.com/latest/dex/tokens/"
RPC  = os.getenv("RPC_URL") or "https://api.mainnet-beta.solana.com"
UA   = {"User-Agent": "execution-guard/1.0", "Accept": "application/json"}
PAUSE = 0.6
LABELS = {"pumpswap": "Pump.fun Amm", "meteora": "Meteora DLMM", "raydium": "Raydium", "orca": "Orca"}
_DEC = {}

def _get(url, t=15):
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read())

def get_decimals(mint, default=6):
    if mint in _DEC: return _DEC[mint]
    try:
        body = json.dumps({"jsonrpc":"2.0","id":1,"method":"getAccountInfo",
                           "params":[mint, {"encoding":"base64"}]}).encode()
        h = {"User-Agent": UA["User-Agent"], "Content-Type": "application/json"}
        r = json.loads(urllib.request.urlopen(urllib.request.Request(RPC, data=body, headers=h), timeout=12).read())
        dec = base64.b64decode(r["result"]["value"]["data"][0])[44]
        _DEC[mint] = dec; return dec
    except Exception:
        _DEC[mint] = default; return default

def sol_price():
    try:
        return float(_get("https://frontend-api-v3.pump.fun/sol-price", 8)["solPrice"])
    except Exception:
        try:
            q = _get(f"{JUP}?inputMint={WSOL}&outputMint={USDC}&amount=1000000000&slippageBps=200")
            return int(q["outAmount"]) / 1e6
        except Exception:
            return 0.0

def venues(mint):
    out = {}
    try:
        pairs = _get(DEX + mint).get("pairs") or []
    except Exception:
        return out
    for p in pairs:
        if (p.get("baseToken") or {}).get("address") != mint: continue
        dx = p.get("dexId", "?")
        liq = float((p.get("liquidity") or {}).get("usd") or 0)
        if dx not in out or liq > out[dx]["liq"]:
            out[dx] = {"liq": liq,
                       "qmint": (p.get("quoteToken") or {}).get("address", ""),
                       "qsym": (p.get("quoteToken") or {}).get("symbol", "?"),
                       "mid": float(p.get("priceUsd") or 0)}
    return out

def quote(inp, out, amount, label):
    u = f"{JUP}?inputMint={inp}&outputMint={out}&amount={int(amount)}&slippageBps=5000&onlyDirectRoutes=true&dexes=" + urllib.request.quote(label)
    try:
        r = _get(u); time.sleep(PAUSE)
        return int(r["outAmount"]), float(r.get("priceImpactPct") or 0)
    except Exception:
        time.sleep(PAUSE); return None, None

def to_raw(qm, usd, sol): return int(usd / sol * 1e9) if qm == WSOL else int(usd * 1e6)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mint")
    ap.add_argument("--size-usd", type=float, default=200.0)
    args = ap.parse_args()
    sol = sol_price()
    if not sol:
        print(json.dumps({"error": "no SOL price"})); return
    vens = venues(args.mint)
    if not vens:
        print(json.dumps({"error": "token not found / no pools"})); return
    dec = get_decimals(args.mint)
    results = []
    for dx, info in vens.items():
        label = LABELS.get(dx)
        if not label or info["liq"] < 1000: continue
        amt = to_raw(info["qmint"], args.size_usd, sol)
        tokens, impact = quote(info["qmint"], args.mint, amt, label)
        if not tokens:
            results.append({"venue": dx, "liquidity_usd": round(info["liq"]),
                            "executable_price_usd": None, "note": "no direct route at this size"})
            continue
        eff = args.size_usd / (tokens / 10**dec)
        mid = info["mid"] or eff
        slip = (eff - mid) / mid * 100 if mid else None
        results.append({
            "venue": dx, "liquidity_usd": round(info["liq"]), "quote": info["qsym"],
            "mid_price_usd": round(mid, 10), "executable_price_usd": round(eff, 10),
            "slippage_pct_vs_mid": round(slip, 3) if slip is not None else None,
            "jupiter_impact_pct": round(impact, 3) if impact is not None else None,
        })
    live = [r for r in results if r.get("executable_price_usd")]
    best = min(live, key=lambda r: r["executable_price_usd"]) if live else None
    print(json.dumps({
        "mint": args.mint, "size_usd": args.size_usd, "token_decimals": dec,
        "sol_price": round(sol, 2), "venues": results,
        "best_venue_to_buy": best["venue"] if best else None,
        "disclaimer": "Read-only estimate from live quotes. Not financial advice. Executable price moves between blocks."
    }, indent=2))

if __name__ == "__main__":
    main()
