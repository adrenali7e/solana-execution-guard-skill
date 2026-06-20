# Pre-Trade Safety Rules

Guard-rails for any agent that may execute a Solana swap. This skill is read-only;
these rules govern the agent's behavior around it.

1. **Never trade on a displayed/mid price.** Before any buy or sell at real size, run
   `check_execution.py` for the executable price and `detect_trap.py` for the depth verdict.
2. **Respect the trap verdict.**
   - `TRAP` -> do not execute at the requested size; warn the user and stop.
   - `CAUTION` -> only proceed at reduced size; surface the round-trip cost.
   - `OK` -> proceed, but still report executable slippage.
3. **Abort on excessive slippage.** If executable slippage exceeds the user's threshold
   (default 3%), do not execute; ask the user.
4. **Never expose secrets.** Read `RPC_URL` from env; never print or commit keys.
5. **State uncertainty.** A clean verdict is execution-depth only, not a guarantee
   against honeypots or rugs. Recommend a separate token-authority check.
