"use client";

import { useEffect, useState } from "react";
import { api } from "../lib/api";

interface Stats {
  signals_total: number;
  signals_today: number;
  rejected_setups_total: number;
}

export default function OverviewPage() {
  const [health, setHealth] = useState<Record<string, string> | null>(null);
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    api.health().then(setHealth).catch((e) => setError(String(e)));
    api.signalStats().then(setStats).catch(() => undefined);
  }, []);

  return (
    <>
      <h1>Overview</h1>
      <p className="subtitle">COMEX Gold Futures — research &amp; signals only, no live execution.</p>

      {error && (
        <div className="card" style={{ marginBottom: 16 }}>
          <span className="badge err">BACKEND UNREACHABLE</span>
          <p className="muted" style={{ marginTop: 8 }}>{error}</p>
        </div>
      )}

      <div className="grid">
        <div className="card">
          <div className="label">System Status</div>
          <div className="value">
            {health ? (
              <span className={`badge ${health.status === "ok" ? "ok" : "err"}`}>
                {health.status?.toUpperCase()}
              </span>
            ) : (
              <span className="badge warn">…</span>
            )}
          </div>
        </div>
        <div className="card">
          <div className="label">Run Mode</div>
          <div className="value">{health?.run_mode ?? "—"}</div>
        </div>
        <div className="card">
          <div className="label">Order Execution</div>
          <div className="value">
            <span className="badge ok">DISABLED BY DESIGN</span>
          </div>
        </div>
        <div className="card">
          <div className="label">Signals Today</div>
          <div className="value">{stats?.signals_today ?? 0}</div>
        </div>
        <div className="card">
          <div className="label">Signals Total</div>
          <div className="value">{stats?.signals_total ?? 0}</div>
        </div>
        <div className="card">
          <div className="label">Rejected Setups</div>
          <div className="value">{stats?.rejected_setups_total ?? 0}</div>
        </div>
      </div>

      <div className="section-title">Phase Status</div>
      <div className="card">
        <table>
          <tbody>
            <tr><td>Phase 1 — Skeleton, DB, Settings, Secrets</td><td><span className="badge ok">DONE</span></td></tr>
            <tr><td>Phase 2 — Market Data (Databento)</td><td><span className="badge warn">NEXT</span></td></tr>
            <tr><td>Phase 3 — Market Structure Engine</td><td><span className="badge warn">PENDING</span></td></tr>
            <tr><td>Phase 4 — Sweep / MSS / FVG / OB</td><td><span className="badge warn">PENDING</span></td></tr>
            <tr><td>Phase 5 — Strategy + Risk Engine</td><td><span className="badge warn">PENDING</span></td></tr>
            <tr><td>Phase 6 — Telegram Signals</td><td><span className="badge warn">PENDING</span></td></tr>
          </tbody>
        </table>
      </div>
    </>
  );
}
