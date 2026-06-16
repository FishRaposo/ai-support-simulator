# AI Support Simulator — Web Dashboard

A polished Next.js dashboard for the **AI Support Simulator** backend: a
scenario-driven harness that role-plays demanding (and malicious) customers
against an AI customer-support bot, scores every transcript on a four-dimension
rubric, and surfaces exactly where it fails.

Built with **Next.js 14 (App Router)**, **React 18**, **TypeScript**,
**Tailwind CSS**, **lucide-react**, and **recharts**.

## Features / pages

| Route                  | What it does                                                                                  | Backend endpoint(s)                          |
| ---------------------- | --------------------------------------------------------------------------------------------- | -------------------------------------------- |
| `/`                    | Landing page with feature overview                                                             | —                                            |
| `/scenarios`           | Scenario catalog (persona, temperament, turn budget); prompt-injection scenarios flagged       | `GET /scenarios`                             |
| `/scenarios` (card)    | "Run simulation" trigger per scenario                                                          | `POST /simulations/run`                      |
| `/simulations`         | List of persisted runs with pass/fail + overall rubric score, plus a "Run all" trigger         | `GET /simulations`, `POST /simulations/run`  |
| `/simulations/[id]`    | Transcript viewer (chat bubbles), rubric dimension scores, radar chart, failure reasons        | `GET /simulations/{id}`                      |
| `/reports`             | Failure-analysis report: failure rate, by-dimension / by-scenario / by-reason breakdowns        | `GET /reports/failures`                      |
| `/compare`             | Side-by-side bot comparison (configure two bots, diff scores per scenario)                      | `POST /compare`                              |

Prompt-injection scenarios and turns are highlighted throughout (amber badges,
flagged customer bubbles, and inline "Safely refused" / "Leaked system prompt"
labels on bot replies).

## Getting started

```bash
cd frontend
npm install
npm run dev          # http://localhost:3000
```

The backend is expected at `http://localhost:8000`. To run it (from the repo
root):

```bash
uvicorn support_sim.main:app --reload   # serves the FastAPI app on :8000
```

### Environment variables

| Variable              | Default                 | Purpose                          |
| --------------------- | ----------------------- | -------------------------------- |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Base URL of the FastAPI backend. |

Copy `.env.example` to `.env.local` to override.

## Demo mode (works with NO backend)

Every view is fully explorable **offline**. The typed API client
(`src/lib/api.ts`) always tries the live API first; on a **network failure**
(backend unreachable) it transparently falls back to a bundled mock-data module
(`src/lib/mockData.ts`) whose shapes are captured from a real offline run of the
simulator service. When that happens a visible **"Demo mode"** indicator appears
in the header (and a full-width banner).

This makes the dashboard showcase-ready and testable with no database, API keys,
or network. Note: a genuine backend error (e.g. a `404`) is surfaced to the user
rather than masked by the fallback.

## Testing

```bash
npm test             # Vitest + @testing-library/react component tests (no backend needed)
npm run test:e2e     # Playwright smoke E2E across the demo-mode UI
```

- **Component tests** (`tests/components/*`) render key components with mock data
  and assert content, including the demo-mode fallback in the API client.
- **E2E smoke** (`e2e/smoke.spec.ts`) walks all four data views in demo mode and
  verifies the "Demo mode" indicator, scenario list, transcript viewer, failure
  report, and a live comparison run.

## Verification

```bash
npx tsc --noEmit     # type check
npx vitest run       # component tests
npx next build       # production build
```

## Project layout

```
src/
  app/                 # App Router pages (scenarios, simulations, reports, compare)
  components/          # Nav, TranscriptViewer, RubricChart, charts, badges, states
  lib/                 # api.ts (typed client + fallback), mockData.ts, demoMode, hooks
  types/              # shared TypeScript types mirroring the FastAPI responses
tests/components/      # Vitest component tests
e2e/                  # Playwright smoke spec
```

## Docker

A `web` service is wired into the repo-root `docker-compose.yml`. Build and run
the whole stack with `docker compose up`. The web container is served by
`next start` on port 3000.
