// All requests go through the Next.js rewrite to the backend.
// Secrets are write-only: the backend only ever returns masked previews.

export interface Setting {
  key: string;
  category: string;
  value: unknown;
  description: string;
}

export interface Credential {
  name: string;
  provider: string;
  masked_preview: string;
  status: "CONNECTED" | "DISCONNECTED" | "UNTESTED";
  last_success_at: string | null;
  last_error: string;
}

export interface ConnectionTestResult {
  provider: string;
  ok: boolean;
  message: string;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
    cache: "no-store",
  });
  if (!resp.ok) {
    const body = await resp.text();
    throw new Error(`${resp.status}: ${body}`);
  }
  return resp.json() as Promise<T>;
}

export const api = {
  health: () => request<Record<string, string>>("/api/health"),
  listSettings: () => request<Setting[]>("/api/settings"),
  updateSetting: (key: string, value: unknown) =>
    request<Setting>(`/api/settings/${encodeURIComponent(key)}`, {
      method: "PUT",
      body: JSON.stringify({ value }),
    }),
  listCredentials: () => request<Credential[]>("/api/credentials"),
  saveCredential: (name: string, value: string) =>
    request<Credential>("/api/credentials", {
      method: "PUT",
      body: JSON.stringify({ name, value }),
    }),
  testConnection: (provider: string) =>
    request<ConnectionTestResult>(`/api/credentials/test/${provider}`, { method: "POST" }),
  signalStats: () =>
    request<{ signals_total: number; signals_today: number; rejected_setups_total: number }>(
      "/api/signals/stats"
    ),
};
