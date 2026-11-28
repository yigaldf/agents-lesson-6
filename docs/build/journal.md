# Build journal

## 2026-11-28 13:16 — Kickoff closed
Platform Make; Airtable base + attachments; deactivate old "חיפוש חשבוניות" scenario on activation; Anthropic key via credential request.
## 2026-11-28 13:16 — Default taken: agent scope → only mail labelled `invoices/inbox`, because it keeps the agent away from the rest of the personal inbox during the demo.
## 2026-11-28 13:16 — Default taken: S2–S4 and the Opus retry path deferred, because the Make free plan allows 2 active scenarios and the course asks for one working agent plus its config.
## 2026-11-28 13:18 — Phase 1 done: Airtable base appmEKzyFeTSwKeN5 with Invoices/Suppliers/Runs/State, rollups excluding deleted, seed supplier + state. Merged.
## 2026-11-28 13:24 — Phase 2 done: interface 'ניהול חשבוניות' published (dashboard, review, archive, deleted, health, record page), form draft, automations A0/A1 as drafts. Problem: list recordDetailPageId must sit inside hierarchyLevels.level1; text formula cannot be a dropdown — month filter moved to chart. Merged.
## 2026-11-28 13:24 — Default taken: delete/approve = changing status in the record page (no button elements via API), because Interface buttons are not creatable through the MCP.
## 2026-11-28 15:22 — Problem: Claude Gmail connector is read-only (no labels/send). Sent 6 test emails through a Make sender scenario (8862845, now deactivated); scoped the agent with plus-address yigaldf+invoices@gmail.com and reused existing label invoices-saved (Label_55) instead of new labels.
## 2026-11-28 15:22 — Default taken: PDF-only extraction, no Opus retry, no pre-extraction supplier context in v1; summary + Runs via text aggregator, because of Make free-plan limits and time.
## 2026-11-28 15:22 — Blocked: Anthropic connection in Make (credential request 9863289e…) — waiting for Yigal to enter his API key.
## 2026-11-28 15:36 — Problem: Make Gmail/Google/Drive connections (13383477 etc.) disappeared from the team between 13:13 and 13:35 (not deleted by the agent). scenarios_create failed 'Connection not found'. New Gmail credential request ce7e308a… sent; Neon Peach scenario also affected.
## 2026-11-28 15:36 — Blocked: Gmail connection in Make — waiting for Yigal to authorize.
## 2026-11-28 16:35 — Phase 3 done: S1 created in Make (8863547) on dedicated connections (Claude 13491770, Gmail 13492034, Airtable 13492151). Fixes: pick Claude text block by type; new Airtable connection with write scope.
## 2026-11-28 16:35 — Phase 4 done: end-to-end run 6150aabc… SUCCESS, 48 ops, 40 s. 4 invoices + files in Airtable, duplicate skipped, non-invoice skipped, Runs row, summary mail. Scheduled daily 07:00 (next 2026-11-29 07:00).
## 2026-11-28 16:35 — Phase 5 done: AGENT_CONFIG.md updated with effort levels, settings and test results; CLAUDE.md with mistake log.
