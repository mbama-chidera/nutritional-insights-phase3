# Phase 3 implementation

## Scope
- Dedicated Phase 3 Azure resources; preserve Phase 2 evidence.
- Blob change event processes a dataset content version once, with a distributed lease and immutable version outputs.
- Persist cleaned records and precomputed diet chart results in private Blob Storage. Requests read the published cache; never run cleaning or chart calculations.
- Diet controls select precomputed chart views. Keyword search and pagination operate on cleaned recipe records; clearly label this scope in the UI.
- Azure Table Storage database for profiles, salted PBKDF2 password hashes, hashed session tokens and short-lived OAuth state. Azure Storage encryption at rest applies to the database.
- Email/password registration and login, GitHub OAuth authorization-code flow, authenticated API, user name and logout.
- Tests cover version deduplication, cache queries, search/page boundaries, password hashing, expired/revoked sessions and anonymous API rejection.
- Demonstrate two CSV versions and subsequent cache hits; capture only rubric evidence in Edge with taskbar date/time and no cursor.
- Prepare report at end. Team must record its own presentation.

## Status
Deployed: dedicated storage, event subscription, Python Function and Free Static Web App. GitHub OAuth configured with server-only credentials. Ten tests pass, live password/session flow passes, live GitHub sign-in passes, automated UI interactions pass, and the two-version event-driven cache demonstration passes. Required Edge evidence and final report remain outstanding.
