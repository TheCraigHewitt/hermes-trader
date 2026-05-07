# Hostinger VPS Setup

> **PAPER TRADING — NOT FINANCIAL ADVICE.** The default deployment requires `REAL_MONEY=false` and uses Alpaca paper accounts.

1. Provision a Hostinger VPS with the Ubuntu 22.04 LTS template.
2. SSH in as the deploy user.
3. Clone the repo:
   ```bash
   git clone https://github.com/TheCraigHewitt/hermes-trader.git
   cd hermes-trader
   ```
4. Copy env and fill secrets:
   ```bash
   cp .env.example .env
   nano .env
   ```
5. Install `uv` if needed:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   source ~/.bashrc
   ```
6. Install dependencies:
   ```bash
   uv sync
   ```
7. Run the one-time bootstrap:
   ```bash
   uv run python bootstrap.py
   ```
8. Install user systemd timers:
   ```bash
   mkdir -p ~/.config/systemd/user
   cp deploy/systemd/* ~/.config/systemd/user/
   systemctl --user daemon-reload
   systemctl --user enable --now \
     hermes-pre-market.timer \
     hermes-market-open.timer \
     hermes-risk-check.timer \
     hermes-weekly-review.timer \
     hermes-baselines.timer \
     hermes-dashboard-publish.timer
   ```
9. Verify all six timers:
   ```bash
   systemctl --user list-timers | grep hermes
   ```
10. Watch a routine log:
   ```bash
   tail -f logs/hermes-market_open-$(date +%F).jsonl
   ```

Kill switch demo:

```bash
touch memory/locks/PAUSE
# next routine exits before data fetch/orders
rm memory/locks/PAUSE
```
