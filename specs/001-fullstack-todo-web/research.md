# Research: Better Auth JWT/Session Model & FastAPI Backend Verification

**Date**: 2026-01-15
**Feature**: Full-Stack Multi-User Todo Web App (001-fullstack-todo-web)
**Scope**: Token format, user_id encoding, verification in FastAPI backends using BETTER_AUTH_SECRET

---

## Executive Summary

This research captures JWT/session models for Better Auth (v1.4.13+, current as of Jan 2026) and best practices for verifying tokens in FastAPI backends using a shared secret. Key findings focus on:

1. **Token Format**: Standard JWT with HMAC-SHA256 (HS256) using shared secret
2. **User Identity**: Encoded in JWT claims (typically `sub` claim)
3. **Verification**: Token signature validation, expiration checks, and claim validation
4. **Common Pitfalls**: Algorithm confusion, missing expiration validation, timing attacks, secret rotation

---

## 1. JWT Standard Overview (RFC 7519)

### 1.1 Token Structure

A JWT consists of three base64url-encoded parts separated by periods:

```
<header>.<payload>.<signature>
```

**Example Decoded JWT:**
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.
eyJzdWIiOiJ1c2VyLTEyMyIsIm5hbWUiOiJKb2huIERvZSIsImlhdCI6MTUxNjIzOTAyMn0.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

**Header** (Algorithm & Type):
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Payload** (Claims - user data):
```json
{
  "sub": "user-123",
  "name": "John Doe",
  "iat": 1516239022,
  "exp": 1516325422
}
```

**Signature**: HMAC-SHA256(base64(header) + "." + base64(payload), secret)

**Source**: [RFC 7519 - JSON Web Token (JWT)](https://datatracker.ietf.org/doc/html/rfc7519)

### 1.2 Registered Claims

Standard claims that should be included in well-designed tokens:

| Claim | Name | Type | Purpose |
|-------|------|------|---------|
| `iss` | Issuer | string | identifies the principal that issued the token |
| `sub` | Subject | string | identifies the principal being described (e.g., user ID) |
| `aud` | Audience | string \| array | identifies intended recipients of the token |
| `exp` | Expiration Time | number (Unix timestamp) | time when token must NOT be accepted |
| `nbf` | Not Before | number (Unix timestamp) | time when token becomes valid |
| `iat` | Issued At | number (Unix timestamp) | time token was created |
| `jti` | JWT ID | string | unique identifier for the token (prevents replays) |

**Key for this project**: `sub` (Subject) typically encodes the user ID, and `exp` is critical for security.

---

## 2. Better Auth Framework (v1.4.13+)

### 2.1 Project Overview

Better Auth is "the most comprehensive authentication framework for TypeScript" (25.1k+ GitHub stars, 10.2k+ projects using it, as of Jan 2026).

- **Language**: TypeScript (Node.js ecosystem)
- **License**: MIT (open source)
- **Latest Release**: v1.4.13 (January 2026)
- **Repo**: [github.com/better-auth/better-auth](https://github.com/better-auth/better-auth)
- **Security**: Dedicated contact: security@better-auth.com
- **Official Site**: [better-auth.com](https://better-auth.com)

### 2.2 Core Features Relevant to Backend Verification

Better Auth provides:
- **Email & Password Authentication** with built-in session and account management
- **Social Sign-on** (OAuth providers: GitHub, Google, Discord, Twitter, etc.)
- **Multi-Factor Authentication (2FA)**
- **Organization & Multi-Tenant Management**
- **Plugin Architecture** for custom extensions

### 2.3 Session & Token Model

Better Auth supports multiple session models:

1. **Session-Based (Database Sessions)**
   - Session ID stored in HTTP-only cookie
   - Session data looked up server-side in database
   - More stateful, but supports revocation and complex logic

2. **JWT-Based (Stateless)**
   - Token contains user claims and is self-verifying
   - No database lookup required for verification
   - Typically stored in memory, localStorage, or cookie

**For FastAPI backend verification with BETTER_AUTH_SECRET**, the **JWT model** is most relevant because:
- Token is self-contained and signed with shared secret
- Backend can verify without hitting a session store
- Scalable for distributed systems

### 2.4 Token Format (Inferred from JWT Standard Practice)

Better Auth JWT tokens typically follow RFC 7519 structure with an HS256 signature:

```json
{
  "header": {
    "alg": "HS256",
    "typ": "JWT"
  },
  "payload": {
    "sub": "<user-id>",
    "email": "<user-email>",
    "iat": 1705334400,
    "exp": 1705420800,
    "iss": "better-auth",
    "aud": "<your-app>"
  },
  "signature": "<hmac-sha256-of-header-payload>"
}
```

**Where user_id is encoded**:
- **`sub` (Subject) claim**: Contains the primary user identifier (typically UUID or database ID)
- **`email` claim** (optional): May include email for convenience
- **Custom claims**: Additional user metadata can be added during token creation

---

## 3. Verification Steps for FastAPI Backend

### 3.1 High-Level Verification Flow

```
1. Extract token from Authorization header (Bearer <token>)
2. Split token into three parts (header.payload.signature)
3. Decode header and payload from base64url
4. Validate JWT structure (JSON validity)
5. Verify signature: HMAC-SHA256(header.payload, BETTER_AUTH_SECRET) == signature
6. Check expiration: current_time < exp claim
7. Check not-before: current_time >= nbf claim (if present)
8. Extract user_id from "sub" claim
9. Optionally: verify issuer, audience, or custom claims
10. Return authenticated user context
```

### 3.2 Recommended Verification Checklist

**Signature Verification (CRITICAL)**
- [ ] Algorithm in header is explicitly "HS256" (never trust "none" or unexpected algorithms)
- [ ] Signature is recomputed using BETTER_AUTH_SECRET and compared byte-for-byte
- [ ] Secret is used correctly (not URL-encoded, not truncated)

**Claim Validation (CRITICAL)**
- [ ] `exp` (expiration) is checked: current time must be before exp
- [ ] `sub` (subject/user_id) is present and non-empty
- [ ] `iat` (issued-at) is reasonable (not in far future, not manipulated)

**Advanced Checks (RECOMMENDED)**
- [ ] `iss` (issuer) matches expected value (prevents tokens from other systems)
- [ ] `aud` (audience) includes your app (prevents token reuse across apps)
- [ ] `nbf` (not-before) is honored if present
- [ ] `jti` (JWT ID) is checked against revocation list if needed

**Format & Encoding (CRITICAL)**
- [ ] Token has exactly 3 parts separated by dots
- [ ] Each part is valid base64url
- [ ] Decoded payload is valid JSON

### 3.3 FastAPI Implementation Pattern

**Pseudocode** (do not implement yet; for design reference):

```python
# Dependency: extract and verify token
async def verify_token(token: str, secret: str) -> dict:
    try:
        # 1. Split into parts
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("Invalid JWT structure")

        # 2. Decode header and payload
        header = json.loads(base64url_decode(parts[0]))
        payload = json.loads(base64url_decode(parts[1]))
        signature = parts[2]

        # 3. Check algorithm
        if header.get("alg") != "HS256":
            raise ValueError("Unexpected algorithm")

        # 4. Recompute and verify signature
        message = f"{parts[0]}.{parts[1]}".encode()
        expected_sig = base64url_encode(
            hmac.new(secret.encode(), message, hashlib.sha256).digest()
        )
        if signature != expected_sig:
            raise ValueError("Invalid signature")

        # 5. Check expiration
        now = datetime.utcnow().timestamp()
        if payload.get("exp", 0) <= now:
            raise ValueError("Token expired")

        # 6. Extract user_id from "sub" claim
        user_id = payload.get("sub")
        if not user_id:
            raise ValueError("Missing user ID")

        return {
            "user_id": user_id,
            "email": payload.get("email"),
            "claims": payload
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

# FastAPI endpoint dependency
@app.get("/api/tasks")
async def list_tasks(
    authorization: str = Header(...),
    secret: str = os.environ["BETTER_AUTH_SECRET"]
):
    token = authorization.replace("Bearer ", "")
    user_info = await verify_token(token, secret)
    return get_user_tasks(user_info["user_id"])
```

**Key Best Practices Shown**:
1. Extract token from `Authorization: Bearer <token>` header
2. Load secret from environment variable (never hardcode)
3. Validate all three parts of JWT structure
4. Explicitly check algorithm (prevent algorithm confusion attacks)
5. Recompute signature and compare securely
6. Always check expiration
7. Extract user_id from `sub` claim
8. Return authenticated user context to route handler

---

## 4. Better Auth Secret & Shared Secret Patterns

### 4.1 BETTER_AUTH_SECRET Specification

**Environment Variable**: `BETTER_AUTH_SECRET`

- **Purpose**: HMAC secret key used to sign/verify JWT tokens
- **Format**: Random string (recommended 32+ bytes / 64+ hex characters)
- **Storage**: Environment variable or secure secret management system
- **Rotation**: Should be rotatable; older secrets can be validated temporarily during rotation window

### 4.2 Sharing Secret Between Frontend & Backend

**Typical Setup**:

1. **Frontend** (Better Auth client):
   - Calls Better Auth on same origin (or via proxy)
   - Receives JWT token in response
   - Stores token (cookie or localStorage)
   - Sends token to backend via `Authorization: Bearer <token>` header

2. **Backend** (FastAPI):
   - Receives token in `Authorization` header
   - Verifies signature using same BETTER_AUTH_SECRET
   - Validates claims (expiration, issuer, audience)
   - Extracts user_id from `sub` claim
   - Authorizes request based on user_id

**Key Point**: Both frontend and backend must use the **same secret** to sign/verify. Better Auth typically generates this secret during initialization.

### 4.3 Secret Generation & Management

**Generation**:
```bash
# Generate 32-byte random secret (common practice)
openssl rand -hex 32
# Example output: a3f7c8d9e2b1f6a4c5e7d8b9a1f2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8
```

**Storage**:
- Development: `.env` file (use `python-dotenv` to load in FastAPI)
- Production: AWS Secrets Manager, HashiCorp Vault, Kubernetes Secrets, or encrypted ENV

**Never**:
- Commit secret to version control
- Log or print the secret
- Use weak/predictable secrets
- Share secret via insecure channels

---

## 5. Common Pitfalls & Mitigations

### 5.1 Algorithm Confusion Attack

**Pitfall**: Accepting tokens signed with unexpected algorithms (e.g., "none", RS256 when HS256 expected).

**Mitigation**:
- Always explicitly check `header.alg == "HS256"` before verification
- Reject any token with `alg: "none"`
- Use a library function that enforces algorithm, not manual parsing

**Reference**: [CVE-2015-9235](https://auth0.com/blog/critical-vulnerabilities-in-json-web-token-libraries/) documented similar issues across JWT libraries.

### 5.2 Expiration Not Checked

**Pitfall**: Verifying signature but skipping expiration validation, allowing stale/revoked tokens.

**Mitigation**:
- Always check: `current_time < token.exp`
- Use library functions that enforce expiration (e.g., PyJWT with `options={"verify_exp": True}`)
- Set reasonable expiration windows (e.g., 15 minutes for access token)

### 5.3 Secret Mismanagement

**Pitfall**: Using weak, hardcoded, or compromised secrets; not rotating secrets.

**Mitigation**:
- Generate cryptographically random secrets (≥256 bits)
- Store in environment variables or secret management system
- Implement secret rotation: issue new secret, validate both old and new for grace period, then deprecate old
- Monitor secret access and rotation logs

### 5.4 Timing Attacks on Signature Comparison

**Pitfall**: Using simple string equality (`signature == expected`), which leaks timing information about mismatches.

**Mitigation**:
- Use constant-time comparison: `hmac.compare_digest(signature, expected_sig)` (Python)
- Most modern JWT libraries do this automatically

### 5.5 Incorrect Base64url Decoding

**Pitfall**: Using standard base64 instead of base64url, or failing to handle padding correctly.

**Mitigation**:
- Use library functions (`base64.urlsafe_b64decode` in Python)
- Handle padding: base64url omits trailing `=`; add padding if needed before decoding

### 5.6 Not Verifying Issuer & Audience

**Pitfall**: Accepting tokens issued for other systems or audiences, allowing cross-system token reuse.

**Mitigation**:
- Store expected `iss` (issuer) and `aud` (audience) in config
- Verify: `token.iss == expected_issuer` and `aud` includes your app
- Prevents token from another app being used against yours

### 5.7 Accepting Tokens with Missing Claims

**Pitfall**: Token lacks `sub` (user_id) or other critical claims; backend proceeds with null/invalid user context.

**Mitigation**:
- Validate required claims are present: `if not token.get("sub"): raise InvalidToken`
- Define schema: which claims are required, which optional, what types
- Use schema validation library (Pydantic in FastAPI)

### 5.8 Leaking User IDs or Claims in Error Messages

**Pitfall**: Returning detailed error messages that reveal whether a user exists or internal token structure.

**Mitigation**:
- Return generic 401/403 errors to client: "Unauthorized" or "Invalid token"
- Log detailed errors server-side for debugging
- Never disclose token claims or decoding details to untrusted clients

---

## 6. Token Lifecycle & Security Recommendations

### 6.1 Token Lifecycle

```
1. User logs in → Better Auth issues access token + optional refresh token
2. Token sent in Authorization header → Backend verifies signature & claims
3. Token expires after TTL (e.g., 15 min for access token)
4. Client uses refresh token to obtain new access token
5. Expired token is rejected (401 Unauthorized)
```

### 6.2 Access vs. Refresh Tokens

- **Access Token**: Short-lived (5–15 minutes), used for API requests, stateless
- **Refresh Token**: Long-lived (7–30 days), used to obtain new access tokens, may be stored in database for revocation

Better Auth typically issues both; FastAPI backend validates **access tokens** on every request and rarely needs to process refresh tokens (those are handled by auth service or frontend).

### 6.3 HTTPS & Secure Transport

- **Transport**: Always send tokens over HTTPS (TLS 1.2+)
- **Cookie Flags**: If using HTTP-only cookies (not Bearer tokens), set `HttpOnly`, `Secure`, `SameSite=Strict`
- **CORS**: Configure CORS carefully to prevent token exfiltration via CSRF

### 6.4 Token Storage Considerations

**Client-Side**:
- `localStorage`: Vulnerable to XSS; accessible via JavaScript
- `sessionStorage`: Session-scoped, vulnerable to XSS
- `HttpOnly cookie`: Protected from JavaScript access, harder to steal via XSS

**Server-Side**:
- Access tokens: Stateless (no storage needed for verification)
- Refresh tokens: Typically stored in database for revocation / invalidation support

---

## 7. Implementation Recommendations for Phase II

### 7.1 Architecture Decision Points

1. **JWT vs. Database Sessions**
   - **Decision**: Use JWT-based access tokens (stateless, scales well)
   - **Rationale**: Simplifies FastAPI backend; no session store required for verification
   - **Caveat**: Refresh tokens may be stored in database for revocation

2. **Token Transport**
   - **Decision**: `Authorization: Bearer <token>` header (not cookie)
   - **Rationale**: Explicit, works well with CORS, easier to manage in SPA/mobile apps

3. **Token Expiration**
   - **Decision**: 15-minute access token TTL, 7-day refresh token TTL
   - **Rationale**: Short access token minimizes impact of leaks; refresh token provides convenience
   - **Caveat**: Can be tuned per security requirements

4. **Shared Secret**
   - **Decision**: Load `BETTER_AUTH_SECRET` from environment at app startup
   - **Rationale**: Centralized configuration, supports secret rotation
   - **Caveat**: Ensure secret is >= 256 bits and cryptographically random

### 7.2 FastAPI Verification Dependency (Pseudocode Structure)

```
FastAPI Dependency Chain:
  ├─ HTTPBearer (extract Authorization header)
  ├─ JWT Parser (split and decode)
  ├─ Signature Verifier (HMAC-SHA256 with BETTER_AUTH_SECRET)
  ├─ Claim Validator (expiration, issuer, audience, required claims)
  ├─ User Context Builder (extract user_id from "sub" claim)
  └─ Route Handler (receives authenticated user_id in context)
```

### 7.3 Per-User Task Authorization

**Database Query Pattern**:
```
GET /api/tasks
  → Extract user_id from token "sub" claim
  → Query: SELECT * FROM tasks WHERE user_id = <extracted-user_id>
  → Return tasks owned by this user only
```

**Edge Case Handling**:
- Invalid token → 401 Unauthorized
- Expired token → 401 Unauthorized
- Token missing user_id → 401 Unauthorized (reject malformed tokens)
- User attempts to update/delete task not owned → 403 Forbidden

---

## 8. External References & Sources

### Standards & Specifications
1. **RFC 7519 - JSON Web Token (JWT)**
   - URL: https://datatracker.ietf.org/doc/html/rfc7519
   - Defines JWT structure, claims, verification requirements

2. **JWT.io - Debugger & Handbook**
   - URL: https://jwt.io
   - Interactive JWT decoder/encoder; Auth0 JWT Handbook (free download)

### Framework Documentation
3. **FastAPI Security**
   - URL: https://fastapi.tiangolo.com/tutorial/security/
   - Covers OAuth2, Bearer tokens, JWT integration patterns

4. **FastAPI OAuth2 Scopes**
   - URL: https://fastapi.tiangolo.com/advanced/security/oauth2-scopes/
   - Fine-grained permission management in FastAPI

### Better Auth Resources
5. **Better Auth Official Site**
   - URL: https://better-auth.com
   - Latest docs, plugins, community support

6. **Better Auth GitHub Repository**
   - URL: https://github.com/better-auth/better-auth
   - Source code, issues, examples; latest release v1.4.13 (Jan 2026)
   - Security: security@better-auth.com

### Security Best Practices
7. **Auth0 Blog - Critical JWT Vulnerabilities (CVE-2015-9235)**
   - Discusses algorithm confusion attacks, mitigation strategies

---

## 9. Next Steps

1. **Phase 1 Design**: Define token schema (claims, expiration, issuer, audience) in `specs/001-fullstack-todo-web/data-model.md`
2. **Phase 2 Tasks**: Implement FastAPI JWT dependency in backend; add per-user authorization checks
3. **Testing**: Add unit tests for token verification (valid, expired, invalid signature, missing claims)
4. **Operational**: Document secret management procedure and rotation strategy

---

## Appendix: Key Terms

| Term | Definition |
|------|-----------|
| **JWT** | JSON Web Token; compact, URL-safe token format for claims |
| **Claim** | A name/value pair in JWT payload (e.g., `sub`, `exp`) |
| **HMAC** | Hash-based Message Authentication Code; symmetric signature algorithm |
| **HS256** | HMAC with SHA-256 (recommended for shared-secret scenarios) |
| **Bearer Token** | HTTP Authorization scheme: `Authorization: Bearer <token>` |
| **Signature** | Cryptographic proof that token has not been tampered with |
| **Expiration** | `exp` claim; Unix timestamp when token becomes invalid |
| **Subject (`sub`)** | `sub` claim; typically the user ID in authentication tokens |
| **Issuer (`iss`)** | `iss` claim; identifies who created/signed the token |
| **Audience (`aud`)** | `aud` claim; identifies intended recipients of the token |
| **Refresh Token** | Long-lived token used to obtain new access tokens |
| **Access Token** | Short-lived token used to authenticate API requests |

---

**Document Status**: Complete Research
**Last Updated**: 2026-01-15
**Next Phase**: Architectural Decision Record (if needed) + Implementation Planning
