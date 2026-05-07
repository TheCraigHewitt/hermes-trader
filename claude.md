# Agent Editing Instructions

- Never edit `memory/` by hand mid-run. Runtime writes must go through atomic memory helpers.
- Never modify past journals, plans, or reflections. They are public commitments and receipts.
- Never relax guardrails: paper-only default, account isolation, position caps, drawdown halt, cost halt, universe lock.
- Never change `hermes.md`, `memory/strategy.md`, `agent/prompts/*.md`, or guardrail thresholds during the live held-out window except crash-only bug fixes documented in journals.
- Use Python 3.11+ and `uv`. No `requirements.txt`.
- Write tests before behavior changes.
