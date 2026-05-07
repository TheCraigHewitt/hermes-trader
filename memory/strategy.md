# Hermes Trader — Strategy v1

**This file is the draft of `memory/strategy.md` that ships in the `hermes-trader` repo.** It is read by the agent verbatim on every cycle. Frozen at end of W2.

---

## What this strategy is

Position-trading framework for a paper-traded S&P 500 + sector-ETF account. This is a demonstration strategy for a YouTube video about an AI agent with persistent memory — not a tuned alpha-seeking system, and not the work of a professional portfolio manager.

The strategy is deliberately simple and defensible. It leans on signals that *are* genuinely used by professional investors (insider activity, filings, smart-money flow, congressional disclosures) without claiming to predict returns. The point of the experiment is the journal, not the P&L.

## Investment horizon

- **Position-trading:** typical hold 5–30 trading days. Longer if the thesis remains intact.
- **Not day-trading.** Not scalping. Not overnight gambling on earnings.
- **Cash is a valid position.** The agent does not need to be fully invested. Most days produce no new trades.

## Universe + sizing

- **Long-only.** No shorts.
- **Universe:** S&P 500 constituents + the 11 SPDR sector ETFs (XLK, XLF, XLE, XLV, XLI, XLY, XLP, XLU, XLB, XLRE, XLC). Locked at build time in `data/universe.json`.
- **Single-stock entries:** max 5% of equity per name.
- **Sector ETF entries:** max 10% of equity per ETF (larger because they're inherently diversified).
- **Per-sector exposure** (all positions counted by sector): max 25% of equity.
- **Total position count:** max 20 names. Practical target: 6–12.
- **Cash floor:** 10% of equity at all times. The agent cannot deploy below this.

## Entry rule — the two-of-four filter

A new position is justified only when **at least two of the following four signals** align bullish on the same name (or the dominant component of an ETF) within the past 14 trading days:

1. **Insider buying** (EDGAR Form 4) — open-market purchases by company insiders (officers, directors, 10%+ holders). Excludes option exercises, grants, and 10b5-1 plan dispositions. Threshold: aggregate purchase value > $250K, or two or more distinct insiders within 30 days.
2. **Congressional buying** (QuiverQuant) — a buy disclosure from a member of a committee relevant to the company's sector (Energy, Financial Services, Armed Services, Commerce, Agriculture, Health) within the past 30 days.
3. **Smart-money positioning** (WhaleWisdom 13F) — a top-50-AUM fund initiated or materially increased its position (>15% increase in shares held) in the most recent quarterly filing.
4. **Recent material catalyst** (EDGAR 8-K, news via Perplexity) — a non-earnings event within 14 days that the agent can articulate as *why this signal matters now*. M&A activity, contract wins, regulatory clearances, executive changes, sector-shaping policy announcements.

**The two-of-four rule is not negotiable.** A single hot signal is not enough. The point is convergence.

## Sector-rotation overlay

When fewer than three single-stock theses pass the two-of-four rule in a given week, the agent may take sector-ETF positions based on:

- **Flow concentration:** 3+ Form 4 insider buys in the same sector within 30 days = rotation signal toward that sector ETF.
- **Macro catalysts:** FOMC decisions, major economic data releases, or sector-specific policy events that reset the sector's outlook.

Sector ETF positions are explicitly the "no single-stock thesis is strong enough today" lane. Default to cash before forcing a thesis.

## Exit criteria — any one of these triggers an exit

1. **Trailing stop hit** (server-side via Alpaca, 10% default trail). Non-discretionary. The agent does not get to override.
2. **Thesis invalidated.** The agent re-evaluates each open position daily. If the original signal that justified entry has been contradicted — insider selling, the fund exits, the catalyst falls apart, the rotation signal reverses — the position closes. Even if profitable. **The thesis is the position. Once the thesis is gone, the position is gone.**
3. **Earnings approaching.** Positions held into the 5 trading days before scheduled earnings must be re-justified with an explicit earnings-thesis or closed. Default action: close.
4. **Time-stop.** Any position held > 60 trading days without meaningful thesis development closes by default. Stale theses are dead theses.
5. **Drawdown circuit.** If the system-level drawdown circuit fires, all positions close at next session open. This overrides everything in this file.

## What this strategy explicitly does NOT do

- **No earnings plays.** The agent does not enter into earnings, and exits positions before earnings windows by default.
- **No options.** No leveraged ETFs. No inverse ETFs. No shorts.
- **No day-trading.** The agent does not enter and exit on the same day. Minimum hold is the next trading session.
- **No averaging down.** If a position moves against the thesis, the agent does not add to lower the cost basis. It either holds (if the thesis is intact) or closes.
- **No scaling out** by default. Positions are entered and exited as whole units. (One exception: a sector-rotation cut may be partial if the agent is rebalancing, not exiting the thesis.)
- **No news-reaction trades.** If a story is on CNBC by the time the agent sees it, it's already priced in.
- **No vibes.** Every trade has an articulable thesis written into the journal. "I have a feeling about this one" is not a thesis.

## Why this strategy is honest

This strategy will not consistently beat the market. It is a defensible, multi-signal, position-trading framework that *behaves* like a disciplined retail trader who reads filings would behave. It exists to give the agent something coherent to do — and more importantly, to give the journal something coherent to record.

The journal is the artifact of the experiment. The strategy is the scaffolding that makes the journal worth reading.

If the strategy produces a losing P&L over the held-out window, the video is *still good* because the journal will show real, legible reasoning about real, legible signals. That is the entire point.

## Operator notes (not read by the agent)

- This strategy is designed to produce roughly 25–40 closed positions over a 6–8 week held-out window — enough to populate the trade log and the reflections folder for the video.
- The two-of-four signal threshold is intentionally not too tight. If it produces fewer than ~3 entries per week, the operator may relax it before the held-out window opens (not during).
- The strategy does not prescribe *which* sector ETFs to favor or *which* committees on QuiverQuant to weight more heavily. Those are agent judgment calls, recorded in the journal.
- Frozen at end of W2. Do not edit during the held-out window.
