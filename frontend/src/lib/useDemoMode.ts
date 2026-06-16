"use client";

import { useEffect, useState } from "react";
import { isDemoMode, subscribeDemoMode } from "./demoMode";

/** Subscribe to the global demo-mode flag (mock-data fallback active). */
export function useDemoMode(): boolean {
  const [active, setActive] = useState<boolean>(isDemoMode());
  useEffect(() => {
    setActive(isDemoMode());
    return subscribeDemoMode(setActive);
  }, []);
  return active;
}
