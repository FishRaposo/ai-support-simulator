"use client";

import { FlaskConical } from "lucide-react";
import { useDemoMode } from "@/lib/useDemoMode";

/** A visible indicator shown whenever the app has fallen back to bundled mock
 *  data because the backend is unreachable. */
export default function DemoModeBanner() {
  const demo = useDemoMode();
  if (!demo) return null;
  return (
    <div
      role="status"
      className="border-b border-amber-200 bg-amber-50 px-6 py-2 text-center text-sm text-amber-800"
    >
      <span className="inline-flex items-center gap-2">
        <FlaskConical className="h-4 w-4" />
        <span>
          <strong>Demo mode</strong> — backend not reachable, showing bundled
          sample data.
        </span>
      </span>
    </div>
  );
}

/** Compact pill version for placing inside a nav/header. */
export function DemoModePill() {
  const demo = useDemoMode();
  if (!demo) return null;
  return (
    <span className="badge border border-amber-300 bg-amber-100 text-amber-800">
      <FlaskConical className="h-3.5 w-3.5" />
      Demo mode
    </span>
  );
}
