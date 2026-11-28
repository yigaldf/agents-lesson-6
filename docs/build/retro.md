# Retro — invoice agent build (2026-11-28)

| Phase | Estimate | Actual (wall) | Why the difference |
|---|---|---|---|
| 1 Airtable base | 30m | ~5m | Airtable MCP builds schema in a few calls |
| 2 Interface | 45m | ~25m | 3 retries on page-config shapes (recordDetailPageId placement, text formula as dropdown) |
| 3 Make S1 | 60m | ~2h | Waits on the user: Anthropic key, re-authorising Gmail (connections vanished), Airtable write scope. Free-plan Make hides run details from the API, so each error needed a screenshot |
| 4 E2E test | 30m | ~20m | Two real bugs found and fixed in two runs |
| 5 Config doc | 20m | ~10m | Written while blocked on the key |

Next time: list and scope-check every Make connection at kickoff, and create dedicated agent connections up front.
