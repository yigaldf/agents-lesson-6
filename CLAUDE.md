# agents-lesson-6 — invoice intake agent (course lesson 6)

- Talk to Yigal in Hebrew only. Repo docs are Hebrew RTL (`<div dir="rtl">`); code/commits in English.
- Agent runs in Make (scenario 8863547), Airtable base `appmEKzyFeTSwKeN5`, see `agent/airtable-ids.md`.
- Rebuild the Make blueprint with `python3 agent/make/build_s1.py <anthropic_conn_id>`; never edit `s1.blueprint.json` by hand.

## Mistake log
- **2026-11-28 — Took `content[1].text` from Claude's reply.** With `effort` set, the first content block can be a thinking block, so JSON parsing got an empty value. *Lesson:* always select the text block by type (`first(map(content; "text"; "type"; "text"))`), never by index.
- **2026-11-28 — Reused an existing Make Airtable connection without checking its scopes.** It was read-only (scopesCnt 2) → 403 on create. *Lesson:* before wiring a write path, check the connection's scopes or create a dedicated connection for the agent with the exact modules it needs.
- **2026-11-28 — Assumed Make connections stay put during a session.** The Gmail/Google connections disappeared mid-build. *Lesson:* re-list connections right before `scenarios_create`, and keep the agent on its own dedicated connections.
