# Hermes Trader

> **PAPER TRADING — NOT FINANCIAL ADVICE.**
> This repository is a public demonstration artifact. The default state submits **zero real-money orders**.

Hermes Trader is a single-loop autonomous paper-trading agent that persists its memory as files, publishes pre-market intent before execution, journals plan-vs-execution divergence, and compares itself to three deterministic synthetic baselines.

## Safety defaults

- `REAL_MONEY=false` is the default and required literal value for order submission.
- `memory/locks/PAUSE` halts the next cycle before data fetches or orders.
- `memory/locks/DRAWDOWN_HALT` and `memory/locks/COST_HALT` require manual reset.
- Guardrails are code, not prompt instructions.
- Baselines are synthetic equity curves only; they never use Alpaca broker accounts or submit orders.

## W1 milestone status

This scaffold includes the v0 prompt, routine prompts, bootstrap script, guardrails, memory helpers, tests, deploy skeleton, and dashboard state contract.
