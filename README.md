# Nutritional Insights — Phase 3

Azure dashboard with dataset-version caching and authenticated access.

## Architecture
Static Web App → authenticated Python HTTP Function → private persisted cache.
Blob update event → distributed processing lease → SHA-256 version check → cleaning and chart calculation → immutable snapshot → current-version pointer.

Profiles, salted password hashes, hashed sessions and short-lived OAuth states use Azure Table Storage. Azure Storage encrypts the database at rest. Passwords are never stored in plaintext. GitHub sign-in uses authorization-code exchange on the backend; client secrets stay in Function settings.

## Interaction
Diet selection chooses a precomputed chart view. Keyword search and pagination filter the cleaned recipe records; keyword searches do not recalculate charts. This scope is explicitly labelled in the dashboard.

## Processing semantics
Successful versions are processed once and reused across requests and application restarts. Events are delivered at least once, so a distributed lease serializes workers and a durable version marker suppresses duplicate work. A failed processing attempt can retry; this is not a claim of transactional exactly-once execution under all failures. Publishing the current pointer happens only after the snapshot is available.

## Development
Python 3.12. Install `backend/requirements.txt`, then run `python -m unittest discover -s tests -v`. Required environment variables: `APP_STORAGE_CONNECTION`, `PUBLIC_API_URL`, `DASHBOARD_URL`, `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`. Do not commit secret values.

## Status
Implementation in progress. Deployment, authentication integration, two-version demonstration, evidence and final report must be verified before submission. Do not treat this working version as final evidence.

Team: Mbama Chidera and Abel Fekadu. Record actual contributions accurately.
