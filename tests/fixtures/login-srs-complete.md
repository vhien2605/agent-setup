---
id: login-html-node:requirements
status: IN_REVIEW
scope: login-html-node
dependencies: []
traceability: []
---
# Local login SRS — content-contract reference fixture

## 0. Document control
| Field | Value |
|---|---|
| Revision and owner | Content-contract fixture revision 1; framework test maintainer |
| Inputs | Synthetic PR-001 login, PR-002 protected session, PR-003 safe HTML, PR-004 local reproducibility |
| Applicability | Feature SRS; logical in-memory data model; no database/events/migration required |
| Changes and decisions | Expanded detailed requirements; no actual stakeholder approval or execution claimed |

## 1. Introduction
### Purpose
This is a detailed synthetic fixture for content-validation tests, not evidence
of human approval, implemented authentication or successful browser execution.
Its logical scope is the local HTML/Node login example, without a database,
registration, password reset or production deployment.

## 2. Business and system context
The browser is outside the server's trust boundary. The server owns account
verification, session authority and denial decisions; a cookie is untrusted input.
One explicit demo account is configured locally; restart invalidates sessions.

| Actor | Goal | Permission | Source |
|---|---|---|---|
| Visitor | Authenticate and view understandable feedback | Public login form; no protected content without a valid session | PR-001, PR-003 |
| Authenticated visitor | View protected content and end current access | Protected page only while session is valid; current-session logout | PR-002 |
| Local developer | Start and inspect the disposable demo | Explicit local configuration and test execution; no production authority | PR-004 |

## 3. System overview
The required journey is: obtain the native form, submit credentials across the browser/server trust boundary, evaluate the request and account, establish a temporary session, check current authority before protected access, and revoke authority on logout/expiry. This describes required behavior, not existing code. Concrete routes/modules remain a design checkpoint; no external service, persistent account database or production deployment is assumed.

## 4. Provisional data model
| Entity | Field | Type | Validation | Sensitivity |
|---|---|---|---|---|
| Account | Identifier | Required string | Exact match against explicitly configured account; duplicate input rejected | Local identity |
| Account | Password verifier | Salt and derived bytes | Salted scrypt-derived verifier; raw password not retained for later comparison | Credential secret |
| Session | Reference | Opaque random string | Unpredictable generation; resolve to an active session, never trust cookie presence alone | Session secret |
| Session | Expires at | Absolute timestamp | Current time strictly less than issuance time plus 900 seconds | Security state |
| Failed-attempt window | Failures and window start | Count and timestamp | Five failed authentications within 60 seconds trigger temporary denial | Abuse-control state |
| Login request | Identifier and password | Form strings | Required, no duplicate fields; whole body bounded by 8192 bytes | Sensitive input |

Account and session lifecycles are independent. Sessions reference the configured
account; logout/expiry revoke session authority without deleting that account.
Logical entities do not mandate a SQL schema or persistent storage.

## 5. Functional requirements
### FR-001 — Display a usable login form
- Source: PR-001, PR-003; local HTML-only interaction scope.
- Actor: Visitor without an authenticated session.
- Preconditions: Configured loopback server is running.
- Inputs: Navigation to the public login operation; no credentials in the URL.
- Main flow: Server returns HTML with identifier/password labels, appropriate input types/autocomplete, submit control and a visible status region.
- Postconditions: Visitor can complete and submit the form without JavaScript; no authenticated session is granted by navigation.
- Error cases: Prior failure feedback remains generic; submitted password/session reference is not echoed into HTML.
- Acceptance criteria: Inspect associated labels and password control; a credential-free form GET never authorizes protected content.

### FR-002 — Authenticate and rotate the current session
- Source: PR-001, PR-002; explicit demo-account choice.
- Actor: Visitor presenting credentials at the same-origin login operation.
- Preconditions: Account is configured; request is valid and not temporarily denied by the failed-attempt policy.
- Inputs: Exactly one identifier and one password encoded as a form body.
- Main flow: Validate the request, verify credentials against the account verifier, establish a fresh session and enable protected access.
- Postconditions: Successful authentication issues a new session reference; the prior current-session reference no longer grants access after rotation.
- Error cases: Wrong identifier/password produces the same visible failure category and no new session; invalid/origin-denied/rate-denied requests cannot authenticate.
- Acceptance criteria: Correct fixture credentials enable protected content; both wrong-identifier and wrong-password cases remain denied without sensitive disclosure; the replaced cookie cannot authorize.

### FR-003 — Enforce session lifetime on protected content
- Source: PR-002; 900-second session lifetime.
- Actor: Visitor requesting protected content.
- Preconditions: Server has current session state; client cookie may be missing, unknown, valid, expired or revoked.
- Inputs: Session reference supplied in the request cookie.
- Main flow: Resolve the reference server-side and check current authority and absolute expiry before returning protected HTML.
- Postconditions: Protected content is returned only for a currently valid session.
- Error cases: Missing/unknown/revoked/expired references and a server restart all deny protected content, even when a cookie exists.
- Acceptance criteria: With a controlled clock, access before expiry succeeds and access exactly at issuance plus 900 seconds is denied.

### FR-004 — End the current session
- Source: PR-002; logout outcome.
- Actor: Visitor issuing a same-origin logout request.
- Preconditions: Current session may be valid or absent; server is running.
- Inputs: Current session cookie and a valid same-origin state-change request.
- Main flow: Revoke the current session if present, clear the browser cookie and return an unauthenticated destination/status.
- Postconditions: Replaying the prior reference cannot grant protected access.
- Error cases: Absent session does not crash or create a session; cross-origin state changes are rejected and do not mutate session authority.
- Acceptance criteria: After logout the old cookie is denied; repeated logout remains safe and unauthenticated.

### FR-005 — Require explicit local configuration
- Source: PR-004; no production/dependency-install scope.
- Actor: Local developer starting the application.
- Preconditions: Supported Node runtime is available.
- Inputs: Explicit demo identifier/password and local port configuration.
- Main flow: Validate configuration before listening and bind only to 127.0.0.1.
- Postconditions: Configured demo is reachable locally; no third-party dependency or database is required.
- Error cases: Missing/invalid credentials fail startup before listening; no source-code default password, secret log or public bind is allowed.
- Acceptance criteria: Missing-config invocation fails; valid-config invocation reports only safe startup information and serves the local interface.

### Use cases and acceptance scenarios
UC-001 links FR-001/FR-002: given a configured local server and an unauthenticated
visitor, correct credentials lead to protected access; wrong identifier/password
does not. The expected result is the public guarantee, not a copied implementation.

UC-002 links FR-003/FR-004: given an active session, protected access fails at the
absolute expiry boundary and after logout, even with the prior cookie.

UC-003 links FR-005/NFR-001/NFR-002: missing configuration, unsafe origin, invalid
input and rate-window denial cannot establish session authority or expose secrets.

### Edge cases
Boundary values below come from the accepted limits (8192-byte body, five failures
per 60 seconds, 900-second session). Exact-boundary outcomes (EC-001, EC-002, EC-003)
are proposed in this unapproved revision and need explicit review.

#### EC-001 — Request body at and above the limit
- Condition: A login request body of exactly 8192 bytes, and one of 8193 bytes.
- Expected behavior: The 8192-byte body MUST be parsed normally; the 8193-byte body MUST be rejected without authenticating and MUST NOT create a session or echo the body.
- Requirements: FR-002, NFR-002

#### EC-002 — Sixth failed attempt within 60 seconds
- Condition: Five failed attempts have occurred in the current 60-second window and a sixth request arrives, with a wrong or a correct password.
- Expected behavior: The sixth request MUST be denied as rate-limited without authenticating, MUST NOT create a session, and MUST NOT reveal whether the credential was correct.
- Requirements: FR-002, NFR-002

#### EC-003 — Session reference at the 900-second boundary
- Condition: A protected request presents a session reference whose age is exactly 900 seconds.
- Expected behavior: The server MUST treat the session as expired and deny protected content.
- Requirements: FR-003

#### EC-004 — Reuse after logout or restart
- Condition: A cookie from a session that was logged out, or that predates a server restart, is replayed.
- Expected behavior: The server MUST deny protected content, MUST NOT recreate the session, and MUST clear the cookie in the response.
- Requirements: FR-003, FR-004

#### EC-005 — Missing or empty configured credentials
- Condition: The configured account identifier or password is absent or empty at startup.
- Expected behavior: The process MUST exit non-zero before listening and MUST NOT log the credential value.
- Requirements: FR-005

## 6. State and behavioral models
| State | Event | Condition | Next state | Observable result |
|---|---|---|---|---|
| Unauthenticated | Submit login | Correct credentials and admissible request | Active session | New cookie and protected access |
| Unauthenticated | Submit login | Incorrect credentials | Unauthenticated | Generic failure, no new session |
| Active session | Successful login | Existing current reference | New active session | Old current reference revoked |
| Active session | Protected request | Time reaches absolute expiry | Expired | Protected content denied |
| Active session | Logout | Same-origin request | Revoked | Cookie cleared; replay denied |
| Failed-attempt window below limit | Failed authentication | Fifth failure inside window | Temporarily denied | Subsequent attempts denied until reset |
| Temporarily denied | New attempt | Window reset condition met | Admissible attempt | Credential evaluation may proceed |

No authorization follows from an unverified cookie, stale login screen state or
previous successful request. Request-origin and input validation precede mutation.

## 7. Business rules and validation
| Rule | Input or condition | Validation | Failure outcome | Source |
|---|---|---|---|---|
| Credential proof | Identifier/password pair | Compare the configured account using a salted verifier | Generic authentication failure; no new session | FR-002 |
| Session authority | Cookie/session reference | Resolve active state and absolute lifetime | Deny protected content | FR-003 |
| Same-origin mutation | Login/logout request | Validate the accepted origin policy before state changes | Deny unsafe mutation | NFR-001 |
| Input bounds | Request body and duplicate fields | At most 8192 bytes; reject malformed or duplicate credential fields | No session; bounded error response | NFR-002 |
| Attempt window | Prior failed authentications | Enforce the five-failures/60-seconds boundary | Temporary login denial | NFR-002 |

## 8. Quality requirements
### NFR-001 — Credential and session safety
- Source: PR-003 and local-demo security constraints.
- Attribute: Authentication integrity and credential privacy.
- Environment: One local HTTP process handling untrusted browser requests.
- Metric: Password-verifier representation, session-reference generation, cookie flags and origin-control outcomes.
- Threshold: Salted scrypt verifier; unpredictable session references; HttpOnly/SameSite=Strict cookie; denied cross-origin mutation; no credential/session-secret logs.
- Assessment: Behavioral denial/rotation tests plus source inspection of crypto, cookie generation and logging; no TLS/production assurance inferred.

### NFR-002 — Bounded invalid and abusive requests
- Source: Accepted example limits: body 8192 bytes; five failures in 60 seconds.
- Attribute: Resource bounds and safe error behavior.
- Environment: Single local demo server; deterministic time control for boundary tests.
- Metric: Accepted body bytes, failed-attempt count/window and authentication outcomes for malformed/duplicate inputs.
- Threshold: Reject bodies above 8192 bytes and malformed/duplicate fields; deny further attempts after five failures within the active window until reset.
- Assessment: Below/equal/above input-size cases, five/six-failure cases and window-reset cases, with an independent expected outcome.

### NFR-003 — Usable and non-sensitive HTML
- Source: PR-003 and no-JavaScript form interaction.
- Attribute: Accessibility and input privacy.
- Environment: Native HTML form in a supported browser, plus backend HTML contract checks.
- Metric: Label associations, password/autocomplete semantics, keyboard submission and feedback/response contents.
- Threshold: Inputs have accessible labels; native keyboard submission works; visible generic failure does not echo the password or session secret.
- Assessment: HTML contract checks plus actual browser/keyboard exercise when available; unavailable browser evidence is explicitly unverified.

## 9. Constraints and interfaces
The scope is a local loopback HTML/Node.js demo with explicit account configuration and no third-party dependencies, database, registration, password recovery or public deployment. Local HTTP does not establish production TLS or authentication assurance. Migration and external-event models are not needed because this scope has no existing persistent data or external consumers.

### Detailed design and interfaces
| Operation | Input | Success | Errors | Authorization | Owner |
|---|---|---|---|---|---|
| Public login view | Navigation without credentials | Native HTML form | Safe generic error view when appropriate | Public, no session grant | Design/interface phase owns concrete URI and status mapping |
| Credential submission | Single identifier/password form pair | Fresh session and protected destination | Generic auth failure; invalid, oversized, origin-denied or limited request | Same-origin admissible request | Interface phase must fix exact transport mapping before code |
| Protected view | Session cookie | Protected HTML | No protected content for absent/stale authority | Active unexpired server-side session | FR-003 and accepted session boundary |
| Logout | Current cookie and state-change request | Revocation and cookie clearing | Unsafe origin denied; missing session handled safely | Same-origin request | FR-004 and interface checkpoint |

This fixture specifies observable guarantees without inventing approved routes,
status codes, storage files or browser runs. Concrete transport mapping belongs
to an explicitly reviewed design frontier; implementation cannot precede it.

## 10. Requirement traceability
| Requirement | Source PR or US | Use case | TC or design frontier | Status |
|---|---|---|---|---|
| FR-001 | PR-001, PR-003 | UC-001 | Test-design owner: form/HTML cases | Planned, not executed |
| FR-002 | PR-001, PR-002 | UC-001 | Test-design owner: correct/incorrect login and rotation | Planned, not executed |
| FR-003 | PR-002 | UC-002 | Test-design owner: session and exact-expiry cases | Planned, not executed |
| FR-004 | PR-002 | UC-002 | Test-design owner: logout/replay/origin cases | Planned, not executed |
| FR-005 | PR-004 | UC-003 | Test-design owner: configuration/bind cases | Planned, not executed |
| NFR-001 | PR-003 | UC-001, UC-003 | Security/design owner: crypto/cookie/origin/log checks | Planned, not executed |
| NFR-002 | PR-004 | UC-003 | Test-design owner: body/duplicate/attempt-window boundaries | Planned, not executed |
| NFR-003 | PR-003 | UC-001 | Verification owner: HTML and actual keyboard checks | Browser availability not verified |

## 11. Appendix
### Impact and compatibility
| Surface | Before | After | Compatibility | Owner |
|---|---|---|---|---|
| Local browser journey | No demo login behavior | Form, protected view and logout | New local feature; no existing customer contract replaced | Product/design |
| Sensitive state | No configured account/session | Explicit local verifier and temporary sessions | No persistence migration; restart invalidates sessions | Security/design |
| Developer setup | No executable demo | Documented configuration and tests | No third-party service or public deployment | Implementation/review |

### Dependencies and ambiguities
The fixture assumes only a local Node runtime and explicit demo configuration.
HTTP status/URI mapping, test seam shape and browser availability are owned design
or verification frontiers, not claimed accepted implementation facts.
Any unresolved detail that prevents a behavioral oracle must block that phase.
No database, broker, migration or role model is silently introduced.

### Acceptance criteria
- Every FR has inputs, actor, pre/postconditions, error paths and an independent outcome.
- Data, session/rate states, validation rules and NFR limits agree.
- Every requirement has a source and a TC owner/frontier without invented execution.
- This fixture passing content checks is not user acceptance or proof of runtime safety.
