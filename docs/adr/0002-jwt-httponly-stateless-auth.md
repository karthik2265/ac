# ADR 0002: Stateless Auth via GitHub OAuth + JWT in httpOnly Cookie

**Status:** Accepted

## Context

Adding authentication required choosing a provider, a session model, and a storage mechanism for the token in the browser.

The audience is developers — GitHub OAuth eliminates the email/password flow (no password hashing, no password-reset emails, no email verification) and matches where the users already have an account.

For session state, the alternative to a stateless JWT was storing sessions in Postgres and issuing a session ID cookie. That would have required a `sessions` table, session cleanup jobs, and a DB read on every authenticated request.

## Decision

Use GitHub OAuth as the sole identity provider. After the OAuth callback, the backend exchanges the code for a GitHub access token, fetches the user's profile, upserts a row in `users`, and issues its own signed JWT as an `httpOnly` cookie. The JWT carries the user's internal UUID, username, and avatar URL. No `sessions` table exists.

The `state` parameter of the OAuth request encodes the `next` URL so the user is redirected back to their original page after login.

## Alternatives Considered

- **Email + password:** Requires password hashing, reset flows, and email verification — significant scope for a side project where all users are developers.
- **Server-side sessions in Postgres:** Enables instant server-side logout and session enumeration, but adds a table, a DB read per request, and a cleanup job. The marginal security gain doesn't justify the complexity at this scale.
- **JWT in localStorage:** Simpler to implement in the frontend, but vulnerable to XSS. The httpOnly cookie is strictly better.

## Consequences

- Logout is handled by clearing the cookie; there is no server-side invalidation. A stolen JWT is valid until expiry.
- Adding a second OAuth provider (Google, etc.) later is additive — the JWT and user table are provider-agnostic.
- The `state` round-trip parameter must be validated on callback to prevent CSRF.
