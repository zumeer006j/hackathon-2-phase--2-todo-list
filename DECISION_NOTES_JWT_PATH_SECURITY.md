# Decision Notes: JWT Authentication with user_id Path Parameters

**Date:** 2026-01-15
**Status:** Research Complete - Ready for Architecture Review
**Audience:** Backend Architects, Security Team, Implementation Team

---

## Quick Decision Summary

| Question | Answer | Confidence |
|----------|--------|------------|
| Should we trust path parameters for authorization? | **No.** JWT token is single source of truth. Path parameter is validation layer only. | High |
| What HTTP status for authorization failures? | **403 Forbidden** (regardless of whether resource exists) | High |
| Can we include user_id in path like `/api/{user_id}/tasks`? | **Yes, but with strict validation.** Validate path user_id matches JWT user_id before granting access. | High |
| How do we prevent user enumeration? | **Return consistent errors.** Use 403 for all authorization failures, never differentiate based on resource existence. | High |
| Where do we derive user identity from? | **JWT token claims (sub/user_id).** Never from path parameters. | High |

---

## Recommended Architecture Pattern

```
┌─────────────────────────────────────────────────────────────┐
│ Request: GET /api/users/123/tasks                           │
│ Header: Authorization: Bearer eyJhbGc...                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│ Step 1: Authenticate (Verify JWT)                           │
│  - Validate signature using public key                      │
│  - Check expiration                                         │
│  - Extract claims: sub="123", roles=["user"]                │
│  - If invalid → return 401 Unauthorized                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│ Step 2: Authorize (Check Path vs JWT)                       │
│  - Extract authenticated_user_id from JWT: 123              │
│  - Extract requested_user_id from path: 123                 │
│  - Verify: authenticated_user_id === requested_user_id      │
│  - If mismatch → return 403 Forbidden (no details)          │
│  - If admin role → grant access                             │
│  - If mismatch → return 403 Forbidden                       │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│ Step 3: Execute (Fetch Resource)                            │
│  - Query tasks where userId=123                             │
│  - Return tasks (empty array if none)                       │
└─────────────────────────────────────────────────────────────┘
```

---

## Key Design Principles

### Principle 1: Cryptography as Source of Truth
**Rule:** JWT tokens are cryptographically signed and verified. Path parameters are user-supplied and untrusted.

**Implementation:** Always extract authenticated identity from JWT, never from path.

```javascript
// ✅ CORRECT
const authenticatedUserId = jwt.verify(token, secret).user_id;

// ❌ WRONG
const authenticatedUserId = req.params.userId;  // Attacker can change this!
```

### Principle 2: Defense-in-Depth Validation
**Rule:** Even if JWT is trusted, validate that path parameter matches before executing business logic.

**Implementation:** Compare path parameter to JWT identity, return 403 if mismatch.

```javascript
if (String(authenticatedUserId) !== String(requestedUserId)) {
  return res.status(403).json({ error: 'Forbidden' });
}
```

### Principle 3: Prevent Information Leakage
**Rule:** Return identical error responses whether resource doesn't exist or user lacks permission.

**Implementation:** Return 403 without explaining why (preventing enumeration).

```javascript
// ❌ BAD: Leaks information
if (!taskExists) res.status(404);     // User learns task doesn't exist
if (!hasAccess) res.status(403);      // User learns task exists but can't access

// ✅ GOOD: Consistent response
return res.status(403).json({ error: 'Forbidden' });  // Attacker learns nothing
```

### Principle 4: Role-Based Override
**Rule:** Admins should be able to access other users' resources when needed.

**Implementation:** Check both ownership and admin role.

```javascript
if (
  authenticatedUserId !== requestedUserId &&
  !userRoles.includes('admin')
) {
  return res.status(403).json({ error: 'Forbidden' });
}
```

---

## Security Threats Addressed

### Threat 1: Authorization Bypass via Path Injection
**Attack:** Attacker with valid JWT for user 123 requests `/api/users/999/tasks`
**Mitigation:** Validate path user_id matches JWT user_id before granting access
**Control:** Two-stage authorization check

### Threat 2: User Enumeration
**Attack:** Attacker probes endpoints to discover which user IDs exist based on response codes
**Mitigation:** Return same error (403) for both "user doesn't exist" and "user exists but access denied"
**Control:** Consistent error handling across all authorization failures

### Threat 3: Privilege Escalation via Token Forgery
**Attack:** Attacker creates fake JWT claiming to be admin
**Mitigation:** Validate JWT signature using secure algorithm (RS256, HS256) and server-side secret
**Control:** JWT verification with algorithm whitelist

### Threat 4: Token Replay Attack
**Attack:** Attacker uses captured JWT token in new request after token expires
**Mitigation:** Always check token expiration during verification
**Control:** JWT exp claim validation

---

## OWASP Compliance Mapping

| OWASP Risk | Mitigation Implemented |
|-----------|------------------------|
| **API1:2023 - Broken Object Level Authorization** | Validate path user_id matches JWT user_id; explicit authorization check before data access |
| **API2:2023 - Broken Authentication** | JWT signature validation; algorithm whitelist; expiration check |
| **API3:2023 - Broken Object Property Level Authorization** | Role-based checks; admin override support |
| **API5:2023 - Broken Function Level Authorization** | Function-level role checks on protected endpoints |

---

## Implementation Checklist

### Authentication (Verify JWT)
- [ ] Validate JWT signature using public key or secret
- [ ] Verify algorithm is in whitelist (e.g., only HS256, not "none")
- [ ] Check token expiration (exp claim)
- [ ] Validate issuer (iss claim) if using multiple token sources
- [ ] Validate audience (aud claim) to prevent token reuse across services
- [ ] Extract user_id/sub claim as authenticated identity

### Authorization (Check Path vs JWT)
- [ ] Parse user_id from request path
- [ ] Compare path user_id to JWT authenticated user_id
- [ ] Return 403 Forbidden if mismatch (unless user is admin)
- [ ] Check user roles/permissions from JWT for fine-grained access
- [ ] Return 403 Forbidden if role check fails

### Error Handling (Prevent Enumeration)
- [ ] Return 403 Forbidden for all authorization failures
- [ ] Never include specific reason in error message (e.g., don't say "user doesn't exist")
- [ ] Return 401 Unauthorized only for authentication failures (invalid/missing token)
- [ ] Return 500 Internal Server Error for server-side errors (never expose stack trace)
- [ ] Log authorization failures server-side with full context (but don't expose to client)

### Input Validation
- [ ] Validate user_id format (regex or type check)
- [ ] Ensure user_id is within expected range
- [ ] Sanitize error messages before returning to client

### Monitoring & Logging
- [ ] Log all authorization failures (with timestamp, user, resource, reason)
- [ ] Alert on repeated 403 errors from same IP (potential attack)
- [ ] Monitor token expiration / refresh patterns (potential token reuse)

---

## URL Design Recommendation

### Option A: Resource-Specific (Recommended for multi-user context)
```
GET  /api/users/{userId}/tasks
POST /api/users/{userId}/tasks
GET  /api/users/{userId}/tasks/{taskId}
```
**Use when:** Managing multiple users' resources (admin panel, shared workspace)
**Authorization:** Validate path userId matches JWT userId or check admin role

### Option B: Contextual Identity (Recommended for single-user perspective)
```
GET  /api/me/tasks
POST /api/me/tasks
GET  /api/me/tasks/{taskId}
```
**Use when:** Typical user accessing their own resources (SPA, mobile app)
**Authorization:** No path comparison needed; "me" always resolves to authenticated user
**Advantage:** Simpler authorization logic; no path/JWT mismatch possible

### Option C: Hybrid (Combine both for flexibility)
```
GET  /api/users/{userId}/tasks        (admin can access any user)
GET  /api/me/tasks                     (user accesses own tasks)
```
**Use when:** Need to support both user and admin workflows
**Authorization:** Complex; requires role-based logic

**Recommendation for this project:** Start with **Option B** (contextual identity) for simplicity. Add Option A if admin features needed later.

---

## Code Pattern Examples

### Middleware Pattern (Recommended)

```javascript
// Middleware: Extract and validate JWT
const authenticateJWT = (req, res, next) => {
  const token = req.headers.authorization?.split(' ')[1];
  if (!token) return res.status(401).json({ error: 'Unauthorized' });

  try {
    req.user = jwt.verify(token, process.env.JWT_SECRET, {
      algorithms: ['HS256'],
      issuer: 'your-app.com'
    });
    next();
  } catch (err) {
    return res.status(401).json({ error: 'Invalid token' });
  }
};

// Middleware: Authorize user access
const authorizeUserAccess = (req, res, next) => {
  const authenticatedUserId = req.user.sub;
  const requestedUserId = req.params.userId;

  if (
    String(authenticatedUserId) !== String(requestedUserId) &&
    !req.user.roles?.includes('admin')
  ) {
    return res.status(403).json({ error: 'Forbidden' });
  }
  next();
};

// Endpoint
app.get(
  '/api/users/:userId/tasks',
  authenticateJWT,
  authorizeUserAccess,
  (req, res) => {
    // Authorization passed; safe to fetch
    const tasks = getTasks(req.params.userId);
    res.json(tasks);
  }
);
```

### Alternative: Inline Authorization

```javascript
app.get('/api/users/:userId/tasks', (req, res) => {
  // Step 1: Authenticate
  const token = req.headers.authorization?.split(' ')[1];
  if (!token) return res.status(401).json({ error: 'Unauthorized' });

  let user;
  try {
    user = jwt.verify(token, process.env.JWT_SECRET);
  } catch (err) {
    return res.status(401).json({ error: 'Invalid token' });
  }

  // Step 2: Authorize
  if (
    String(user.sub) !== String(req.params.userId) &&
    !user.roles?.includes('admin')
  ) {
    return res.status(403).json({ error: 'Forbidden' });
  }

  // Step 3: Execute
  res.json(getTasks(req.params.userId));
});
```

---

## Testing Strategy

### Unit Tests to Add

1. **JWT Validation**
   - Valid token with correct signature → Pass
   - Invalid signature → 401 Unauthorized
   - Expired token → 401 Unauthorized
   - Missing token → 401 Unauthorized

2. **Authorization Checks**
   - User 123 accesses /api/users/123/tasks → 200 OK
   - User 123 accesses /api/users/999/tasks → 403 Forbidden
   - User with admin role accesses any user's tasks → 200 OK
   - Mismatch userId in path vs JWT → 403 Forbidden

3. **Enumeration Prevention**
   - Non-existent user ID → 403 Forbidden
   - Existing user ID but no permission → 403 Forbidden
   - Both cases return identical response

### Integration Tests to Add

1. End-to-end authorization flow with valid JWT
2. Unauthorized access attempts
3. Token expiration scenarios
4. Admin override scenarios

---

## Threat Model Summary

| Threat | Severity | Mitigation | Verification |
|--------|----------|-----------|-------------|
| Authorization bypass (wrong user_id in path) | Critical | Validate path matches JWT | Unit test: cross-user access blocked |
| User enumeration (404 vs 403 differentiation) | High | Consistent 403 responses | Test: same error for non-existent and forbidden |
| Token forgery (fake JWT) | Critical | JWT signature validation | Unit test: invalid signatures rejected |
| Token replay (stale token) | High | Check exp claim | Unit test: expired tokens rejected |
| Privilege escalation (claim spoofing) | Critical | Verify JWT signature | Signature validation prevents modification |

---

## References

1. **RFC 7519 - JSON Web Token (JWT)**
   - Defines JWT structure, claims, validation
   - https://datatracker.ietf.org/doc/html/rfc7519

2. **RFC 7231 - HTTP/1.1 Semantics and Content**
   - HTTP status code semantics (401 vs 403 distinction)
   - https://datatracker.ietf.org/doc/html/rfc7231

3. **OWASP Top 10 API Security Risks 2023**
   - API1:2023 - Broken Object Level Authorization
   - API2:2023 - Broken Authentication
   - https://owasp.org/www-project-api-security/

4. **OWASP User Enumeration Attack**
   - Describes enumeration techniques and mitigations
   - https://owasp.org/www-community/attacks/User_Enumeration

5. **MDN Web Docs - HTTP Status Codes**
   - Reference for 401 vs 403 semantics
   - https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/

---

## Next Steps

1. **Code Review:** Share this decision with backend team for feedback
2. **Implementation:** Update API endpoints to follow recommended pattern
3. **Testing:** Add security-focused unit tests per checklist above
4. **Documentation:** Add API documentation with security requirements
5. **Audit:** Schedule security review before production deployment

---

## Approval Sign-Off

- [ ] Architecture Review: ___________________
- [ ] Security Lead: ___________________
- [ ] Backend Lead: ___________________

**Document Location:** `C:\Users\cz 3\Desktop\hackathon 2 phase-2 todo app\phase 2\DECISION_NOTES_JWT_PATH_SECURITY.md`

**Research Document:** `C:\Users\cz 3\Desktop\hackathon 2 phase-2 todo app\phase 2\RESEARCH_JWT_PATH_SECURITY.md`

**PHR Record:** `C:\Users\cz 3\Desktop\hackathon 2 phase-2 todo app\phase 2\history\prompts\general\002-jwt-path-security-research.general.prompt.md`
