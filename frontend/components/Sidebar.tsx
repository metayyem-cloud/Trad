"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const pages = [
  { href: "/", label: "Overview" },
  { href: "/live-market", label: "Live Market" },
  { href: "/active-signals", label: "Active Signals" },
  { href: "/signal-history", label: "Signal History" },
  { href: "/journal", label: "Trade Journal" },
  { href: "/daily-review", label: "Daily Review" },
  { href: "/backtest", label: "Backtest" },
  { href: "/strategy-analytics", label: "Strategy Analytics" },
  { href: "/ai-analytics", label: "AI Analytics" },
  { href: "/settings", label: "Settings" },
  { href: "/connections", label: "API Connections" },
  { href: "/telegram", label: "Telegram" },
  { href: "/data-provider", label: "Data Provider" },
];

export default function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="sidebar">
      <div className="brand">
        GOLD FUTURES
        <small>Signal &amp; Research Platform — PAPER MODE</small>
      </div>
      <nav>
        {pages.map((p) => (
          <Link
            key={p.href}
            href={p.href}
            className={`nav-link ${pathname === p.href ? "active" : ""}`}
          >
            {p.label}
          </Link>
        ))}
      </nav>
    </aside>
  );
}
