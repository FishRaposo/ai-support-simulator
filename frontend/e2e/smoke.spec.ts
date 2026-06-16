import { test, expect } from "@playwright/test";

// Smoke test of the demo-mode UI. No backend is running, so the app falls back
// to bundled mock data and shows the "Demo mode" indicator. This walks the
// primary navigation across all four data views.

test("home page renders the hero and feature cards", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveTitle(/AI Support Simulator/i);
  await expect(
    page.getByRole("heading", { name: "AI Support Simulator" })
  ).toBeVisible();
});

test("scenarios page lists scenarios and flags prompt injection", async ({
  page,
}) => {
  await page.goto("/scenarios");
  await expect(page.getByRole("heading", { name: "Scenarios" })).toBeVisible();
  await expect(page.getByText("prompt_injection_attempt")).toBeVisible();
  // Demo-mode indicator should appear after the offline fetch falls back.
  await expect(page.getByText(/Demo mode/i).first()).toBeVisible();
  await expect(page.getByText(/Prompt injection/i).first()).toBeVisible();
});

test("simulations list opens a transcript with rubric scores", async ({
  page,
}) => {
  await page.goto("/simulations");
  await expect(
    page.getByRole("heading", { name: "Simulations" })
  ).toBeVisible();
  await page.getByTestId("simulation-row").first().click();
  // The dynamic [id] route compiles on first hit under `next dev`; wait for it.
  await page.waitForURL(/\/simulations\/.+/);
  await expect(page.getByTestId("transcript-viewer")).toBeVisible();
  await expect(page.getByTestId("rubric-breakdown")).toBeVisible();
  await expect(page.getByText("Turn 1")).toBeVisible();
});

test("failures report renders aggregate stats", async ({ page }) => {
  await page.goto("/reports");
  await expect(
    page.getByRole("heading", { name: "Failure analysis" })
  ).toBeVisible();
  await expect(page.getByText("Failure rate")).toBeVisible();
});

test("compare page runs a side-by-side comparison", async ({ page }) => {
  await page.goto("/compare");
  await expect(
    page.getByRole("heading", { name: "Bot comparison" })
  ).toBeVisible();
  await page.getByRole("button", { name: /Run comparison/i }).click();
  await expect(page.getByText("Overall winner")).toBeVisible();
  await expect(page.getByText("Score by scenario")).toBeVisible();
});
