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
Live dashboard: https://calm-ground-081f68810.6.azurestaticapps.net

Backend: https://diet-insights-phase3-8567601d.azurewebsites.net/api/health

Authenticated insights: `/api/insights` (anonymous requests correctly return 401).

Verified: ten unit tests; live email registration/login/profile/logout revocation; browser registration/name/filter/search/page/empty/logout checks; live GitHub authorization and return to signed-in dashboard. Two actual blob versions processed automatically, three repeated requests per version reused unchanged cache output, and restoration reused the original processing ID. See `docs/cache-verification.json`.

Submission evidence is complete: fifteen unedited Edge screenshots in `evidence/`, with a rubric-organized report at `output/pdf/Phase-3-Submission-Report.pdf`. Run `scripts/build_report.py` to regenerate the report and submission ZIP. The original PNGs were also saved in Documents as screen-1.png through screen-15.png.

Team presentation must still be recorded by the team. Follow `docs/presentation-guide.md`, including the actual two-version upload demonstration. Azure resources remain running pending owner review and a separate cleanup request.

Team: Mbama Chidera and Abel Fekadu. Record actual contributions accurately.
