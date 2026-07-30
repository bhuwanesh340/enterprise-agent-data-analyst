# Docker Implementation Plan (Decoupled Frontend + Backend)

## Goal

Run backend and frontend as independently buildable and deployable Docker services, with secure communication as a default and enforceable quality gates in CI.

## Non-Negotiable Requirements

- Backend and frontend use separate Dockerfiles and separate images.
- Services run on a private Docker network by default.
- Backend is not publicly exposed unless explicitly configured.
- Frontend communicates only with configured backend base URL.
- CORS is strict allowlist-based (no wildcard in non-dev profiles).
- Secrets are runtime-injected and never baked into images.
- Security headers and TLS termination are required for external ingress profiles.

## Target Service Topology

- frontend: React static app (served by Nginx or Caddy)
- backend: FastAPI app (Uvicorn/Gunicorn)
- ollama: local model service (optional compose profile)
- reverse-proxy: TLS and header hardening (optional compose profile)

Network model:
- edge_net: public-facing network for proxy and frontend
- app_net: private internal network for frontend-backend-ollama communication

Data model:
- backend volumes: data, outputs, logs
- immutable image layers for application code
- optional named volume for model artifacts if ollama is containerized

## Proposed Files

- docker/backend/Dockerfile
- docker/frontend/Dockerfile
- docker/proxy/nginx.conf (or Caddyfile)
- docker/compose/docker-compose.yml
- docker/compose/docker-compose.secure.yml
- docker/compose/.env.example
- scripts/docker/smoke-test.ps1
- scripts/docker/security-check.ps1

## Compose Design

Base compose (developer profile):
- frontend service:
  - built from docker/frontend/Dockerfile
  - environment: BACKEND_BASE_URL
  - depends_on backend healthcheck
  - attaches to app_net
- backend service:
  - built from docker/backend/Dockerfile
  - environment: OLLAMA_HOST, OLLAMA_MODEL, DATA_PATH, OUTPUT_PATH
  - exposes only internal port on app_net in secure profile
  - healthcheck on /api/v1/health
  - mounts named volumes for data and outputs
- ollama service (optional profile):
  - enabled via profile=llm
  - internal-only unless explicitly exposed

Secure override compose:
- adds reverse-proxy service on edge_net
- frontend and backend remain non-public where possible
- TLS cert mount support for local enterprise environments
- hardens headers and request limits

## Image Hardening Standards

Backend image:
- Base image: python:3.12-slim
- Non-root user
- Minimal OS packages and cleaned apt cache
- Install with pinned dependencies
- Read-only filesystem where feasible
- Drop Linux capabilities where possible

Frontend image:
- Multi-stage build: node build stage -> minimal web server runtime
- Runtime as non-root user
- Static asset cache headers and content-type protections
- No secret env values embedded at build time

Shared controls:
- Pin image tags and scan regularly
- Use .dockerignore to avoid leaking local artifacts
- Generate SBOM in CI where possible

## Secure Communication Controls

Application layer:
- Backend validates Origin/Host and enforces strict CORS policy
- API auth strategy compatible with HttpOnly cookies or short-lived tokens
- CSRF protection for cookie-based auth
- Request ID propagation across services

Network layer:
- Private app_net isolates backend from public exposure
- Only reverse proxy publishes ports in secure profile
- Backend listens on internal interface only

Transport layer:
- TLS termination at reverse proxy for external traffic
- Option to enforce mTLS in higher assurance environments

Content security:
- CSP configured in proxy or frontend headers
- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY or SAMEORIGIN
- Referrer-Policy: strict-origin-when-cross-origin
- Permissions-Policy set to minimal required surface

## Environment and Secrets Strategy

Runtime configuration:
- BACKEND_BASE_URL
- FRONTEND_ORIGIN
- API_ALLOWED_ORIGINS
- OLLAMA_HOST
- OLLAMA_MODEL
- DATA_PATH
- OUTPUT_PATH
- LOG_LEVEL

Secrets handling:
- Use Docker secrets or CI-injected environment variables
- Never commit .env with real values
- Keep separate env files per profile (dev, secure, ci)

## Health, Readiness, and Observability

- backend health endpoint: /api/v1/health
- frontend readiness: static index served and API connectivity check endpoint/page
- compose healthchecks and dependency ordering
- structured logs with request_id and service metadata
- log redaction policy for sensitive fields

## CI Pipeline Additions

Add a dedicated workflow or extend existing CI with Docker stages:

1. Build images
- Build backend and frontend images independently
- Fail on Dockerfile lint issues

2. Security checks
- Trivy or Grype vulnerability scans for both images
- Hadolint checks for Dockerfile best practices
- Fail on critical vulnerabilities

3. Compose smoke tests
- Start stack using compose
- Verify frontend can call backend health and a safe read endpoint
- Verify backend not publicly exposed in secure profile

4. Contract and policy checks
- Validate CORS allowlist behavior
- Validate security headers from proxy/frontend
- Validate request_id propagation

5. Artifact and report publishing
- Upload scan reports, compose logs, and smoke-test logs

## Verification Checklist

- Independent start/stop works for frontend and backend containers.
- Frontend can communicate with backend through configured URL only.
- Untrusted origin requests are rejected.
- Backend internal port is unreachable from public interface in secure profile.
- High-impact actions remain approval-gated through API.
- Core user flow works offline with local Ollama profile.

## Implementation Phases

Phase A: Baseline containerization
- Create Dockerfiles and base compose.
- Add healthchecks and volume mappings.

Phase B: Secure networking profile
- Add secure compose override and proxy config.
- Enforce strict CORS and headers.

Phase C: CI quality gates
- Add image scan, lint, compose smoke, and policy checks.

Phase D: Hardening and runbooks
- Add operational docs and incident troubleshooting playbook.
- Add fallback profile for strict offline local execution.

## Definition of Done

- Backend and frontend run independently as separate images.
- Secure compose profile validated with smoke tests.
- CI enforces image quality, vulnerability, and communication policy gates.
- Documentation includes local run, secure run, and troubleshooting paths.
