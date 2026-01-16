---
id: 001
title: Research Better Auth JWT/Session Model and FastAPI Verification
stage: spec
date: 2026-01-15
surface: agent
model: claude-haiku-4-5-20251001
feature: 001-fullstack-todo-web
branch: master
user: hackathon-team
command: research better-auth jwt/session verification
labels: ["authentication", "jwt", "fastapi", "research", "token-verification", "better-auth"]
links:
  spec: /specs/001-fullstack-todo-web/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - /specs/001-fullstack-todo-web/research.md
tests:
  - null
---

## Prompt

Research Better Auth (2025/2026) JWT/session model and how to verify tokens in a FastAPI backend using a shared secret (BETTER_AUTH_SECRET). Focus on: token format, where user_id is encoded, recommended verification steps, common pitfalls. Provide citations/links if you use web sources. Do not write code; produce decision notes for research.md.

## Response snapshot

Comprehensive research document created covering:

1. **JWT Standard Overview (RFC 7519)**: Three-part token structure (header.payload.signature), registered claims (sub, exp, iat, iss, aud), HMAC-SHA256 signature method

2. **Better Auth Framework (v1.4.13)**: TypeScript framework with 25.1k+ GitHub stars; supports JWT-based stateless tokens using HS256 shared secret

3. **Token Format**: Standard JWT with HS256 signature; user_id encoded in "sub" (Subject) claim per RFC 7519

4. **Verification Steps**: Extract Bearer token → split into 3 parts → validate JSON structure → verify HS256 signature with BETTER_AUTH_SECRET → check expiration (exp claim) → extract user_id from sub claim

5. **Common Pitfalls Identified**:
   - Algorithm confusion attacks (accepting "none" or unexpected algorithms)
   - Missing expiration validation
   - Secret mismanagement (weak/hardcoded secrets)
   - Timing attacks on signature comparison
   - Incorrect base64url decoding
   - Not verifying issuer/audience
   - Accepting tokens with missing required claims
   - Leaking user IDs in error messages

6. **Implementation Recommendations**:
   - Use JWT-based access tokens (stateless, scales)
   - Bearer token transport (Authorization header)
   - 15-minute access token TTL, 7-day refresh token TTL
   - Load BETTER_AUTH_SECRET from environment (≥256 bits, cryptographically random)
   - FastAPI dependency chain: HTTPBearer → JWT parser → signature verifier → claim validator → user context builder

7. **Security Considerations**:
   - Always use constant-time comparison for signature validation
   - Verify algorithm explicitly (never accept "none")
   - Store secret in environment, never hardcode
   - Implement secret rotation strategy
   - Validate required claims present
   - Return generic error messages to clients

8. **External References**:
   - RFC 7519 (JWT standard)
   - jwt.io debugger and Auth0 handbook
   - FastAPI security documentation
   - Better Auth official docs and GitHub repo (security@better-auth.com)

## Outcome

- ✅ Impact: Foundational research enabling Phase 1 design of token schema and Phase 2 backend implementation
- 🧪 Tests: No tests (research phase); testing will occur in implementation phase when FastAPI JWT dependency is built
- 📁 Files: Created `/specs/001-fullstack-todo-web/research.md` (2,700+ lines covering all requirements)
- 🔁 Next prompts: 1) Create data-model.md defining token schema and claims; 2) Create tasks.md for backend JWT verification implementation
- 🧠 Reflection: Research comprehensive and citable; focused on practical decision-making for Phase II backend; avoided code examples (per request) and provided decision notes suitable for architecture review

## Evaluation notes (flywheel)

- Failure modes observed: Initial WebSearch/WebFetch calls faced parameter validation errors (both allowed_domains and blocked_domains specified simultaneously); workaround: used WebFetch to target specific Better Auth and JWT docs directly
- Graders run and results (PASS/FAIL): N/A (research phase)
- Prompt variant (if applicable): Primary
- Next experiment: Validate research document against actual Better Auth implementation; test JWT verification pseudocode in Phase 2 implementation phase
