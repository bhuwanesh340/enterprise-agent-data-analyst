# Frontend Architecture Contract (React)

## Purpose

Define non-negotiable architecture and quality standards for the decoupled React frontend so the application remains professional, secure, maintainable, and user friendly.

## Stack Contract

- Framework: React + TypeScript
- Build tool: Vite
- Routing: React Router
- Server state: TanStack Query
- Client state: Zustand (or Redux Toolkit if state complexity grows)
- UI system: MUI with centralized design tokens
- Validation: zod + React Hook Form
- Testing: Vitest, Testing Library, Playwright

## Layering Contract

- `src/pages`: Route-level composition only.
- `src/features`: Domain feature modules (upload, schema, query, analysis, report, history, approvals).
- `src/components`: Reusable presentational components.
- `src/api`: HTTP client wrappers and endpoint bindings only.
- `src/state`: UI-only local state (not server-cache duplication).
- `src/app`: App bootstrap, providers, route guards, layout shell.

Rules:
- Pages may depend on features/components, but features must not depend on pages.
- API client code must not import UI components.
- Business logic and SQL execution stay in backend.

## UX Contract

- Design language must be clean, enterprise-professional, and simple.
- Navigation model: left-side primary navigation + contextual workspace panels.
- Responsive behavior: desktop-first with mobile-safe fallbacks.
- Accessibility: WCAG 2.1 AA baseline, keyboard navigable controls, proper landmarks, visible focus states.
- Feedback contract: every mutation has loading, success, and error states.
- Explainability contract: query answer views always show confidence, assumptions, and data provenance.

## Security Contract

- No credentials or secrets in localStorage/sessionStorage.
- Authentication strategy must be compatible with HttpOnly cookies.
- If cookie auth is used, CSRF protection is mandatory.
- Strict origin policy with backend CORS allowlist.
- Frontend must be deployable as an independent Docker image with environment-based backend URL configuration.
- Frontend container must communicate only with approved backend endpoint(s).
- User-provided content is escaped/sanitized before render.
- Markdown rendering uses safe parser settings (no unsafe HTML execution).
- Download/export actions must surface explicit approval state from backend.

## Observability Contract

- Every request carries or receives a `request_id` for correlation.
- Frontend logs include severity and correlation metadata without leaking sensitive data.
- Workflow status UI displays current step and terminal outcome (`completed` or `failed`).

## Performance Contract

- Lazy load route modules.
- Use query caching and stale-time policies to reduce redundant API calls.
- Virtualize large tables where needed.
- Keep initial bundle lean and avoid heavy chart libraries on first paint unless required.

## Quality Gates

- Lint, type-check, and unit tests must pass before merge.
- Accessibility checks for critical pages (upload, query, results, report).
- Contract tests must verify frontend payload compatibility with backend responses.
- End-to-end smoke flow required: upload -> schema -> query -> result -> report -> history.
- Container smoke tests required: frontend and backend images start independently and communicate successfully over secure configuration.
