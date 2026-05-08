#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example. Fill secrets, then re-run ./deploy/install.sh"
  exit 1
fi

uv sync
uv run pytest tests -q

mkdir -p "$HOME/.config/systemd/user"
cp deploy/systemd/* "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now   hermes-pre-market.timer   hermes-market-open.timer   hermes-risk-check.timer   hermes-weekly-review.timer   hermes-baselines.timer   hermes-dashboard-publish.timer

echo "Hermes Trader timers enabled:"
systemctl --user list-timers | grep hermes || true

echo "Next: run uv run python bootstrap.py after .env contains real paper-trading credentials."
