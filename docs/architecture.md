# Architecture

The project is a monorepo with independent frontend and backend applications. The frontend communicates with the backend only through the versioned REST API under `/api/v1`.

The backend keeps HTTP concerns in `api`, application orchestration in `application`, business concepts in `domain`, and external resources in `infrastructure`. The initial release exposes system endpoints and a Pluggy connectivity check. It does not implement authentication, bank connections, synchronization, or AI.

The Pluggy adapter is server-side only. It exchanges credentials for a temporary API key through Pluggy's `POST /auth` endpoint, caches that key in memory, and never sends secrets or the key to the frontend. Provider-specific details remain inside `infrastructure/integrations/pluggy`.

The frontend uses a mobile-first application shell. Mobile devices receive bottom navigation, while desktop layouts use a sidebar. Theme values are centralized as CSS design tokens, and the shell includes iOS safe-area padding.

PostgreSQL is reachable only inside the Docker Compose network. The backend port is bound to localhost for development. Future production deployment can map the frontend to Firebase Hosting, add Firebase Authentication, and run the backend on Cloud Run without changing the API boundaries. No external resources are provisioned by this project.

## External reference

The Pluggy authentication contract follows the [official Pluggy Quickstart](https://docs.pluggy.ai/pt/docs/quickstart), which documents `POST /auth`, the `apiKey` response, and the two-hour API key lifetime.
