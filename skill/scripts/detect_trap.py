#!/usr/bin/env python3
"""
detect_trap.py -- LIQUIDITY TRAP detector. Read-only. Does NOT trade.

A pool can look deep by TVL yet be shallow in execution (concentrated liquidity sitting away
from the active price). This compares headline TVL against the REAL in-venue round-trip cost
at a test size, and flags the divergence -- the "deep by TVL, brutal in execution" case.

Usage:
    python detect_trap.py <TOKEN_MINT> [--size-usd 200] [--trap-threshold 8] [--caution-threshold 3]
"""
import sys, json, time, argparse, urllib.request

WSOL = "So11111111111111111111111111111111111111112"
JUP  = "https://lite-api.jup.ag/swap/v1/quote"
DEX  = "https://api.dexscreener.com/latest/dex/tokens/"
UA   = {"User-Agent": "execution-guard/1.0", "Accept": "application/json"}
PAUSE = 0.6
LABELS = {"pumpswap": "Pump.fun Amm", "meteora": "Meteora DLMM", "raydium": "Raydium", "orca": "Orca"}

def _get(url, t=15):
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read())
def sol_price():
    try: return float(_get("https://frontend-api-v3.pump.fun/sol-price", 8)["solPrice"])
    except Exception: return 0.0
def to_raw(qm, usd, sol): return int(usd / sol * 1e9) if qm == WSOL else int(usd * 1e6)
def to_usd(qm, raw, sol): return raw / 1e9 * sol if qm == WSOL else raw / 1e6
def quote(inp, out, amount, label):
    u = f"{JUP}?inputMint={inp}&outputMint={out}&amount={int(amount)}&slippageBps=5000&onlyDirectRoutes=true&dexes=" + urllib.request.quote(label)
    try:
        r = _get(u); time.sleep(PAUSE); return int(r["outAmount"])
    except Exception:
        time.sleep(PAUSE); return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mint")
    ap.add_argument("--size-usd", type=float, default=200.0)
    ap.add_argument("--trap-threshold", type=float, default=8.0)
    ap.add_argument("--caution-threshold", type=float, default=3.0)
    args = ap.parse_args()
    sol = sol_price()
    if not sol:
        print(json.dumps({"error": "no SOL price"})); return
    try:
        pairs = _get(DEX + args.mint).get("pairs") or []
    except Exception:
        print(json.dumps({"error": "token not found"})); return
    best = {}
    for p in pairs:
        if (p.get("baseToken") or {}).get("address") != args.mint: continue
        dx = p.get("dexId", "?"); liq = float((p.get("liquidity") or {}).get("usd") or 0)
        if dx not in best or liq > best[dx]["liq"]:
            best[dx] = {"liq": liq, "qmint": (p.get("quoteToken") or {}).get("address", "")}
    findings = []; worst = 0.0
    for dx, info in best.items():
        label = LABELS.get(dx)
        if not label or info["liq"] < 1000: continue
        X = to_raw(info["qmint"], args.size_usd, sol)
        tok = quote(info["qmint"], args.mint, X, label)
        back = to_usd(info["qmint"], quote(args.mint, info["qmint"], tok, label), sol) if tok else None
        if not back: continue
        cost = (args.size_usd - back) / args.size_usd * 100
        worst = max(worst, cost)
        findings.append({"venue": dx, "headline_tvl_usd": round(info["liq"]),
                         "real_roundtrip_cost_pct": round(cost, 2),
                         "looks_deep_but_shallow": info["liq"] > 50000 and cost > args.caution_threshold})
    if not findings:
        verdict, note = "UNKNOWN", "No direct route to test at this size."
    elif worst >= args.trap_threshold:
        verdict, note = "TRAP", f"At ${args.size_usd:.0f}, in-venue round-trip costs {worst:.1f}% -- deep by TVL, brutal in execution. Do not size up here."
    elif worst >= args.caution_threshold:
        verdict, note = "CAUTION", f"Round-trip cost {worst:.1f}% at ${args.size_usd:.0f}. Usable for small size only."
    else:
        verdict, note = "OK", f"Round-trip cost {worst:.1f}% at ${args.size_usd:.0f}. Depth looks real at this size."
    print(json.dumps({
        "mint": args.mint, "size_usd": args.size_usd, "verdict": verdict,
        "flag": {"TRAP": "RED", "CAUTION": "YELLOW", "OK": "GREEN", "UNKNOWN": "GREY"}[verdict],
        "note": note, "evidence": findings,
        "disclaimer": "Read-only heuristic. Not financial advice. A clean verdict is not a guarantee of safety."
    }, indent=2))

if __name__ == "__main__":
    main()
