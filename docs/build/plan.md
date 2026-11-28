# Build plan — Invoice intake agent (kickoff 2026-11-28 13:16)

Course: lesson 6, optional task — build the agent end to end. Key deliverable:
the agent's model configuration document (model, effort, tools, prompt).
Design: [SPEC.md](../../SPEC.md), [Architecture.md](../../Architecture.md).

## Decisions closed at kickoff
- Platform → Make (team "My Team" 3741937, zone eu1), Claude via the Anthropic Claude app in Make.
- Database + file archive → new Airtable base in "My First Workspace"; files in an Attachment field (Make module `uploadAnAttachment`, ≤ 5 MB).
- Make free plan allows 2 active scenarios → deactivate (not delete) "חיפוש חשבוניות מהשבוע האחרון" when the new agent is activated.
- Anthropic API key → Yigal creates the Make connection himself via a credential-request link; the key is never seen or read.
- Mailbox → yigaldf@gmail.com. The agent reads only mail labelled `invoices/inbox` (a Gmail filter can add it later), so it never touches the rest of the inbox.
- Test data → 4 generated sample invoices (fake suppliers) as PDFs, mailed to Yigal's own address and labelled `invoices/inbox`.
- Process contract → Yigal's standing defaults (auto-merge per phase, branch kept, stop only before irreversible/outward actions, ≤5-line phase reports).

## Phases
| # | Phase | Visible result | Depends on | Est. wall | Est. active | Est. tokens (main cr·out) | Agents |
|---|---|---|---|---|---|---|---|
| 1 | Airtable base: Invoices, Suppliers, Runs, State + demo rows | Base with tables and sample data | — | 30m | 25m | 15M · 30k | 0 |
| 2 | Airtable Interface: dashboard, review queue, archive by year/month, record page with file preview | Clickable interface | 1 | 45m | 35m | 20M · 40k | 0 |
| 3 | Make scenario S1: Gmail → Haiku classify → Sonnet extract → Airtable record + file → labels → summary mail | Scenario saved in Make | 1, Anthropic connection | 60m | 45m | 25M · 60k | 0 |
| 4 | End-to-end test: sample PDFs mailed, scenario run, records + files verified | Real invoices in Airtable | 2, 3 | 30m | 20m | 10M · 20k | 0 |
| 5 | Agent config doc (`AGENT_CONFIG.md`), README links, push | Config doc on GitHub | 3 | 20m | 15m | 8M · 30k | 0 |

## Parallelism map
- All phases are serial (each depends on the base or the scenario); no subagents.

## Deferred (not in this version)
- S2 manual-add webhook, S3 monthly ZIP, S4 watchdog — designed in Architecture.md; need extra Make scenarios beyond the free-plan limit of 2.
- Airtable Automations A1/A2 (edit → aliases, delete metadata) — add if Airtable MCP supports them cheaply; otherwise next version.
- Opus second-attempt path — config documented, not wired in v1.

## Estimation baselines used
§7 of lean-product-build (no prior rows in this project).
