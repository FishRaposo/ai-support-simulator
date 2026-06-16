import "@testing-library/jest-dom";

// jsdom does not implement ResizeObserver, which recharts' ResponsiveContainer
// relies on. Provide a no-op polyfill so chart components render in tests.
class ResizeObserverStub {
  observe() {}
  unobserve() {}
  disconnect() {}
}

if (typeof globalThis.ResizeObserver === "undefined") {
  (globalThis as { ResizeObserver: unknown }).ResizeObserver =
    ResizeObserverStub;
}
