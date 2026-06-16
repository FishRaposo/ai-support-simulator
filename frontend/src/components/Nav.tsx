"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  Bot,
  GitCompareArrows,
  LayoutGrid,
  ListChecks,
} from "lucide-react";
import { DemoModePill } from "./DemoModeBanner";

const NAV_ITEMS = [
  { href: "/scenarios", label: "Scenarios", icon: LayoutGrid },
  { href: "/simulations", label: "Simulations", icon: ListChecks },
  { href: "/reports", label: "Failures", icon: BarChart3 },
  { href: "/compare", label: "Compare", icon: GitCompareArrows },
];

function isActive(pathname: string, href: string): boolean {
  if (href === "/scenarios") {
    return pathname === "/" || pathname.startsWith("/scenarios");
  }
  return pathname.startsWith(href);
}

export default function Nav() {
  const pathname = usePathname() || "/";

  return (
    <header className="sticky top-0 z-20 border-b border-gray-200 bg-white/90 backdrop-blur">
      <nav className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-6 py-3">
        <Link href="/" className="flex items-center gap-2">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-white">
            <Bot className="h-5 w-5" />
          </span>
          <span className="hidden text-base font-bold text-gray-900 sm:inline">
            Support Bot Simulator
          </span>
        </Link>

        <div className="flex items-center gap-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = isActive(pathname, item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  active
                    ? "bg-brand-50 text-brand-700"
                    : "text-gray-600 hover:bg-gray-50 hover:text-brand-600"
                }`}
              >
                <Icon className="h-4 w-4" />
                <span className="hidden md:inline">{item.label}</span>
              </Link>
            );
          })}
        </div>

        <div className="flex items-center gap-3">
          <DemoModePill />
        </div>
      </nav>
    </header>
  );
}
