# Frontend

Mobile-first React and Vite frontend for the Personal Finance Assistant.

## Local setup

Requires Node.js 20 or newer.

```powershell
npm install
npm run dev
```

Copy `.env.example` from the repository root to the repository root as `.env`. Vite reads the root file through `envDir: ".."` and exposes only variables with the `VITE_` prefix. Never put Pluggy credentials in a `VITE_` variable.

The initial routes are `/dashboard`, `/accounts`, `/transactions`, `/reports`, and `/settings`. They contain no financial mock data. Empty, loading, and error state components are ready for future API-backed features.

The shell uses bottom navigation on mobile, a sidebar on desktop, light and dark themes, centralized CSS design tokens, and safe-area support for iOS devices.

## Checks

```powershell
npm run lint
npm run format
npm run test:run
npm run build
```

The frontend is intentionally independent from Docker for fast local development.
