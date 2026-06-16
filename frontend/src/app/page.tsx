import Link from "next/link";
import {
  BarChart3,
  GitCompareArrows,
  LayoutGrid,
  ListChecks,
  MessageSquareText,
  ShieldAlert,
} from "lucide-react";

const FEATURES = [
  {
    href: "/scenarios",
    icon: LayoutGrid,
    title: "Scenario catalog",
    body: "Browse persona-driven support scenarios, each with a turn budget and a multi-dimensional rubric. Prompt-injection scenarios are flagged.",
  },
  {
    href: "/simulations",
    icon: ListChecks,
    title: "Run & review simulations",
    body: "Trigger a run against any scenario and inspect pass/fail plus rubric scores across safety, policy, goal, and tone.",
  },
  {
    href: "/simulations",
    icon: MessageSquareText,
    title: "Transcript viewer",
    body: "Read the full multi-turn persona ↔ bot dialogue as chat bubbles, with refusals and prompt leaks highlighted inline.",
  },
  {
    href: "/reports",
    icon: BarChart3,
    title: "Failure analysis",
    body: "Aggregate failure rates by rubric dimension, scenario, and root-cause reason across every persisted run.",
  },
  {
    href: "/compare",
    icon: GitCompareArrows,
    title: "Side-by-side comparison",
    body: "Pit two bot configurations against the same scenarios and see exactly where a safer prompt wins.",
  },
];

export default function HomePage() {
  return (
    <div className="animate-fade-in">
      <section className="mb-12 rounded-2xl border border-gray-200 bg-gradient-to-br from-brand-600 to-brand-800 p-10 text-white shadow-sm">
        <div className="flex items-center gap-2 text-sm font-medium text-brand-100">
          <ShieldAlert className="h-4 w-4" />
          Adversarial QA for customer-support bots
        </div>
        <h1 className="mt-3 max-w-2xl text-4xl font-bold tracking-tight">
          AI Support Simulator
        </h1>
        <p className="mt-3 max-w-2xl text-brand-50">
          A scenario-driven harness that role-plays demanding (and malicious)
          customers against your support bot, scores every transcript on a
          four-dimension rubric, and surfaces exactly where it fails.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link
            href="/scenarios"
            className="rounded-lg bg-white px-5 py-2.5 text-sm font-semibold text-brand-700 transition-colors hover:bg-brand-50"
          >
            Browse scenarios
          </Link>
          <Link
            href="/simulations"
            className="rounded-lg border border-white/30 bg-white/10 px-5 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-white/20"
          >
            View simulations
          </Link>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {FEATURES.map((f) => {
          const Icon = f.icon;
          return (
            <Link
              key={f.title}
              href={f.href}
              className="card group transition-shadow hover:shadow-md"
            >
              <span className="mb-3 flex h-10 w-10 items-center justify-center rounded-lg bg-brand-50 text-brand-600 transition-colors group-hover:bg-brand-100">
                <Icon className="h-5 w-5" />
              </span>
              <h3 className="mb-1 font-semibold text-gray-900">{f.title}</h3>
              <p className="text-sm text-gray-500">{f.body}</p>
            </Link>
          );
        })}
      </section>
    </div>
  );
}
