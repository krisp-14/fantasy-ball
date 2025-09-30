## Initial automation outline

Create Yahoo Developer app (Confidential, Fantasy Sports Read/Write, localhost redirect).
Store Client ID/Secret as env vars and commit a sample .env.example.
Implement OAuth token bootstrap and on-disk refresh flow (oauth2.json).
Discover current NBA game + league(s); persist league_key.
Build read-only data sync: league settings, roster, schedule, free agents.
Add external schedule/stats ingest (e.g., balldontlie) and cache weekly game counts.
Define category/points config from your league; persist mapping.
Implement “value score” function (per-game × game-count × category weights).
Implement lineup optimizer (start/sit) using value score and position constraints.
Implement streaming finder (drop/add candidates) with roster/positional limits.
Implement FAAB/waiver claim module with bid rules and daily move caps.
Implement trade suggester (1-for-1, 2-for-2) based on category deltas.
Add execution layer: set lineup, submit add/drop/claims, propose/accept/reject trades.
Add safety modes: simulate-only, suggest-only, autopilot with guardrails.
Add Slack/Discord notifier with approve/deny buttons for write actions.
Add action logging/audit trail (CSV/JSON) and rollback notes.
Create daily/weekly orchestrators (morning lineup, evening waivers, weekly plan).
Schedule with GitHub Actions (cron), pinned Python, secrets, and timezone handling.
Implement rate-limit/backoff and deadline/lock window checks.
Add health checks & alerts (run success/fail, token expiry, API errors).
Build draft helper dashboard (tiers, roster balance, live pick reader).
Create test fixtures and dry-run sims against last season data.
Document config knobs (category weights, FAAB caps, move limits, approval mode).
Add versioned configs per league; support multiple teams.
Ship minimal README + quickstart; tag v0 (read-only) → v1 (suggest) → v2 (autopilot).