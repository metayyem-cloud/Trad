"use client";

import { useEffect, useMemo, useState } from "react";
import { api, Setting } from "../../lib/api";

const CATEGORY_LABELS: Record<string, string> = {
  risk: "Risk Management",
  stop_loss: "Stop Loss",
  structure: "Market Structure",
  sweep: "Liquidity Sweep",
  fvg: "Fair Value Gap",
  order_block: "Order Block",
  entry: "Entry Rules",
  session: "Trading Sessions",
  news: "News Filter",
  scoring: "Scoring & Validation",
  strategy: "Strategy Mode",
  ai: "AI Layer",
  data: "Market Data",
  system: "System",
};

function SettingRow({ setting, onSaved }: { setting: Setting; onSaved: () => void }) {
  const [draft, setDraft] = useState(JSON.stringify(setting.value));
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState<"idle" | "ok" | "err">("idle");

  const save = async () => {
    setSaving(true);
    setStatus("idle");
    try {
      let parsed: unknown;
      try {
        parsed = JSON.parse(draft);
      } catch {
        parsed = draft; // treat as plain string
      }
      await api.updateSetting(setting.key, parsed);
      setStatus("ok");
      onSaved();
    } catch {
      setStatus("err");
    } finally {
      setSaving(false);
    }
  };

  return (
    <tr>
      <td style={{ width: "28%" }}>
        <code style={{ fontSize: 12 }}>{setting.key}</code>
        <div className="muted">{setting.description}</div>
      </td>
      <td style={{ width: "45%" }}>
        <input value={draft} onChange={(e) => setDraft(e.target.value)} />
      </td>
      <td style={{ width: "20%" }}>
        <div className="row">
          <button onClick={save} disabled={saving}>
            {saving ? "…" : "Save"}
          </button>
          {status === "ok" && <span className="badge ok">SAVED</span>}
          {status === "err" && <span className="badge err">ERROR</span>}
        </div>
      </td>
    </tr>
  );
}

export default function SettingsPage() {
  const [settings, setSettings] = useState<Setting[]>([]);
  const [error, setError] = useState("");

  const load = () => {
    api.listSettings().then(setSettings).catch((e) => setError(String(e)));
  };
  useEffect(load, []);

  const grouped = useMemo(() => {
    const groups = new Map<string, Setting[]>();
    for (const s of settings) {
      const list = groups.get(s.category) ?? [];
      list.push(s);
      groups.set(s.category, list);
    }
    return groups;
  }, [settings]);

  return (
    <>
      <h1>Settings</h1>
      <p className="subtitle">
        All strategy parameters are stored in the database — nothing is hardcoded. Values are JSON:
        numbers (0.5), booleans (true/false), strings (&quot;BALANCED&quot;), lists ([&quot;LONDON&quot;,&quot;NEW_YORK&quot;]).
      </p>
      {error && <div className="card"><span className="badge err">FAILED TO LOAD</span> <span className="muted">{error}</span></div>}

      {[...grouped.entries()].map(([category, items]) => (
        <div key={category}>
          <div className="section-title">{CATEGORY_LABELS[category] ?? category}</div>
          <div className="card" style={{ padding: 0 }}>
            <table>
              <tbody>
                {items.map((s) => (
                  <SettingRow key={s.key} setting={s} onSaved={load} />
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ))}
    </>
  );
}
