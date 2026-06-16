// A tiny observable flag that records whether the app is serving live API data
// or has fallen back to bundled mock data ("Demo mode"). Components subscribe to
// it via the useDemoMode hook to render the visible Demo-mode indicator.

type Listener = (active: boolean) => void;

let demoActive = false;
const listeners = new Set<Listener>();

export function isDemoMode(): boolean {
  return demoActive;
}

export function setDemoMode(active: boolean): void {
  if (demoActive === active) return;
  demoActive = active;
  listeners.forEach((l) => l(demoActive));
}

export function subscribeDemoMode(listener: Listener): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}
