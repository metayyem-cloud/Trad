"use client";

import { useEffect, useState } from "react";
import { api, Credential } from "../../lib/api";

const CREDENTIALS: { name: string; label: string; provider: string }[] = [
  { name: "OPENROUTER_API_KEY", label: "OpenRouter API Key", provider: "openrouter" },
  { name: "DATABENTO_API_KEY", label: "Databento API Key", provider: "databento" },
  { name: "TELEGRAM_BOT_TOKEN", label: "Telegram Bot Token", provider: "telegram" },
  { name: "TELEGRAM_CHAT_ID", label: "Telegram Chat ID", provider: "telegram" },
  { name: "NEWS_API_KEY", label: "News API Key", provider: "news" },
  { name: "OPENAI_API_KEY", label: "OpenAI API Key (optional)", provider: "openai" },
];

const TESTABLE = ["openrouter", "databento", "telegram", "news", "database"];

export default function ConnectionsPage() {
  const [creds, setCreds] = useState<Record<string, Credential>>({});
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState<string>("");
  const [testResults, setTestResults] = useState<Record<string, { ok: boolean; message: string }>>({});

  const load = () =>
    api
      .listCredentials()
      .then((list) => setCreds(Object.fromEntries(list.map((c) => [c.name, c]))))
      .catch(() => undefined);

  useEffect(() => {
    load();
  }, []);

  const save = async (name: string) => {
    const value = drafts[name];
    if (!value?.trim()) return;
    setBusy(name);
    try {
      await api.saveCredential(name, value.trim());
      setDrafts((d) => ({ ...d, [name]: "" }));
      await load();
    } finally {
      setBusy("");
    }
  };

  const test = async (provider: string) => {
    setBusy(`test:${provider}`);
    try {
      const result = await api.testConnection(provider);
      setTestResults((r) => ({ ...r, [provider]: result }));
      await load();
    } catch (e) {
      setTestResults((r) => ({ ...r, [provider]: { ok: false, message: String(e) } }));
    } finally {
      setBusy("");
    }
  };

  return (
    <>
      <h1>API Connections</h1>
      <p className="subtitle">
        Secrets are encrypted at rest and never returned to the browser — only masked previews are shown.
      </p>

      <div className="card" style={{ padding: 0, marginBottom: 24 }}>
        <table>
          <thead>
            <tr>
              <th>Credential</th>
              <th>Stored Value</th>
              <th>Status</th>
              <th>New Value</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {CREDENTIALS.map(({ name, label }) => {
              const cred = creds[name];
              return (
                <tr key={name}>
                  <td>
                    <strong>{label}</strong>
                    <div className="muted">{name}</div>
                  </td>
                  <td>{cred?.masked_preview || <span className="muted">not set</span>}</td>
                  <td>
                    {cred ? (
                      <span className={`badge ${cred.status === "CONNECTED" ? "ok" : cred.status === "DISCONNECTED" ? "err" : "warn"}`}>
                        {cred.status}
                      </span>
                    ) : (
                      <span className="badge warn">MISSING</span>
                    )}
                    {cred?.last_error && <div className="muted">{cred.last_error}</div>}
                  </td>
                  <td>
                    <input
                      type="password"
                      placeholder="paste new value…"
                      value={drafts[name] ?? ""}
                      onChange={(e) => setDrafts((d) => ({ ...d, [name]: e.target.value }))}
                    />
                  </td>
                  <td>
                    <button onClick={() => save(name)} disabled={busy === name || !drafts[name]?.trim()}>
                      {busy === name ? "…" : "Save"}
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="section-title">Test Connections</div>
      <div className="grid">
        {TESTABLE.map((provider) => {
          const result = testResults[provider];
          return (
            <div className="card" key={provider}>
              <div className="label">{provider}</div>
              <button className="secondary" onClick={() => test(provider)} disabled={busy === `test:${provider}`}>
                {busy === `test:${provider}` ? "Testing…" : "TEST CONNECTION"}
              </button>
              {result && (
                <div style={{ marginTop: 10 }}>
                  <span className={`badge ${result.ok ? "ok" : "err"}`}>{result.ok ? "CONNECTED" : "FAILED"}</span>
                  <div className="muted" style={{ marginTop: 6 }}>{result.message}</div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </>
  );
}
