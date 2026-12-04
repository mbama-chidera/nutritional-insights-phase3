# Phase 3 recording guide

Use the actual instructor time limit. No video is generated or claimed by this project.

## Mbama: processing, persistence and authentication
1. Show architecture and the dedicated Azure resource group.
2. Show datasets/All_Diets.csv and cache/cleaned and cache/versions.
3. Explain SHA-256 content versions, the processing lease, immutable saved results and the current pointer.
4. Upload docs/dataset-v2.csv as datasets/All_Diets.csv. Wait for the dataset version on the dashboard to change. Refresh several times; the processing ID/time and cache output remain unchanged.
5. Restore the original All_Diets.csv. Its original cached result is reused.
6. Explain PBKDF2-SHA256 with random salt and 600,000 iterations. Passwords are never stored directly. The Table Storage database is encrypted at rest by Azure.
7. Explain GitHub authorization-code exchange, one-use state, server-only client secret, profile-based account and expiring opaque session.

## Abel: dashboard demonstration
1. Show signed-out screen; dashboard is hidden. Direct anonymous API access returns 401.
2. Register a demonstration email/password account with a name and sign in.
3. Show the signed-in name and logout button.
4. Select Keto, search chicken, move to page 2 and return. Explain charts use cached diet views while keyword search filters recipes.
5. Show no-match results, clear search, refresh and point out cache metadata/execution time.
6. Sign out and sign back in with GitHub. Show the name and dashboard loaded after redirect.
7. Show GitHub code and test results, summarize actual team contributions.

Do not display passwords, client secrets, session tokens, storage keys or raw settings values in the video. Nutrients are grams per complete recipe, not per serving. The dataset does not support weight-loss/gain or medical recommendations.
