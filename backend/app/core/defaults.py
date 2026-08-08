"""Default strategy/system parameters.

These are SEED VALUES ONLY. On first startup they are inserted into the
`app_settings` table; afterwards the database (edited via the dashboard) is the
single source of truth. Strategy code must read parameters from the settings
service, never from this file directly.

Each entry: key -> (category, value, description)
"""

DEFAULT_SETTINGS: dict[str, tuple[str, object, str]] = {
    # ---- Risk ----
    "risk.default_risk_percent": ("risk", 0.5, "Default risk per trade (% of account)"),
    "risk.max_risk_percent": ("risk", 1.0, "Hard cap on risk per trade (%)"),
    "risk.min_rr": ("risk", 2.0, "Minimum risk/reward vs a logical target"),
    "risk.max_daily_loss_r": ("risk", 2.0, "Stop signaling after this many R lost in a day"),
    "risk.max_consecutive_losses": ("risk", 2, "Stop signaling after N consecutive losses"),
    "risk.account_balance": ("risk", 10000.0, "Account balance used for position sizing"),

    # ---- Stop loss ----
    "sl.atr_period": ("stop_loss", 14, "ATR period on M5 for dynamic SL buffer"),
    "sl.buffer_atr_multiplier": ("stop_loss", 0.15, "SL buffer = multiplier * ATR(M5), behind sweep extreme"),

    # ---- Market structure ----
    "structure.swing_left_bars": ("structure", 3, "Bars to the left required for a swing point"),
    "structure.swing_right_bars": ("structure", 3, "Bars to the right required for a swing point (no lookahead in backtest)"),
    "structure.minimum_swing_distance_atr": ("structure", 0.5, "Minimum distance between swings, in ATR units"),
    "structure.confirmation_mode": ("structure", "close", "MSS break confirmation: close | wick (wick only in aggressive mode)"),

    # ---- Sweep ----
    "sweep.tolerance_ticks": ("sweep", 2, "Tolerance in ticks when detecting a liquidity sweep"),
    "sweep.allow_double_sweep": ("sweep", True, "Treat double sweeps as valid setups"),
    "sweep.false_sweep_filter": ("sweep", True, "Invalidate if price closes strongly back beyond the level before MSS"),

    # ---- FVG ----
    "fvg.min_size_atr": ("fvg", 0.25, "Minimum FVG size as a fraction of ATR"),
    "fvg.max_age_bars": ("fvg", 96, "Maximum FVG age in bars before it is ignored"),

    # ---- Order Block ----
    "ob.min_displacement_atr": ("order_block", 1.0, "Minimum displacement after OB candle, in ATR"),
    "ob.max_age_bars": ("order_block", 96, "Maximum OB age in bars"),

    # ---- Entry ----
    "entry.max_entry_distance_r": ("entry", 0.5, "Invalidate if price moved further than this (in R) from the entry zone — anti-chasing"),
    "entry.allow_displacement_entry": ("entry", True, "Entry mode B: displacement + first pullback into FVG"),
    "entry.signal_expiry_minutes": ("entry", 90, "Expire un-triggered signals after this many minutes"),

    # ---- Sessions (UTC) ----
    "session.allowed_sessions": ("session", ["LONDON", "NEW_YORK"], "Sessions in which signals may be generated"),
    "session.asia_start_utc": ("session", "00:00", "Asia session start (UTC)"),
    "session.asia_end_utc": ("session", "07:00", "Asia session end (UTC)"),
    "session.london_start_utc": ("session", "07:00", "London session start (UTC)"),
    "session.london_end_utc": ("session", "13:00", "London session end (UTC)"),
    "session.newyork_start_utc": ("session", "13:00", "New York session start (UTC)"),
    "session.newyork_end_utc": ("session", "21:00", "New York session end (UTC)"),

    # ---- News ----
    "news.blackout_before_minutes": ("news", 30, "No signals this many minutes before high-impact news"),
    "news.blackout_after_minutes": ("news", 30, "No signals this many minutes after high-impact news"),
    "news.high_impact_events": (
        "news",
        ["CPI", "NFP", "FOMC", "FED_RATE_DECISION", "PCE", "GDP", "UNEMPLOYMENT", "POWELL_SPEECH"],
        "Events treated as high impact for the blackout filter",
    ),

    # ---- Scoring / validation ----
    "score.setup_score_threshold": ("scoring", 60, "Minimum setup score (0-100). Mandatory conditions are still required regardless of score."),
    "score.ai_confidence_threshold": ("scoring", 60, "Minimum AI confidence to approve a signal"),

    # ---- Strategy mode ----
    "strategy.mode": ("strategy", "BALANCED", "CONSERVATIVE | BALANCED | AGGRESSIVE"),

    # ---- AI ----
    "ai.provider": ("ai", "openrouter", "AI provider id: openrouter | openai"),
    "ai.model_id": (
        "ai",
        "openai/o3",
        "OpenRouter model id for setup review / signal explanation (e.g. openai/o3, anthropic/claude-sonnet-4)",
    ),
    "ai.review_model_id": (
        "ai",
        "openai/o3",
        "OpenRouter model id for large-scale daily/historical reviews (may be a cheaper model)",
    ),

    # ---- Market data ----
    "data.provider": ("data", "databento", "Market data provider id"),
    "data.dataset": ("data", "GLBX.MDP3", "Databento dataset for CME Globex"),
    "data.symbol_root": ("data", "GC", "COMEX Gold Futures root symbol"),
    "data.rollover_days_before_expiry": ("data", 3, "Roll to next contract N days before expiration"),

    # ---- System ----
    "system.run_mode": ("system", "PAPER", "LIVE_RESEARCH | PAPER | BACKTEST — order execution does not exist in v1"),
}
