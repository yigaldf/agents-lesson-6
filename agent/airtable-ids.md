# Airtable base — IDs (no secrets)

Base: **חשבוניות – סוכן קליטה** `appmEKzyFeTSwKeN5` (workspace "My First Workspace")

| Table | ID |
|---|---|
| Invoices | `tblyDFvhUYsjbxely` |
| Suppliers | `tblnM5KHu1Z81RLR8` |
| Runs | `tblZO3niwFl2Y3JIc` |
| State | `tblhMKwCNUdOt9tq5` (one record `main` = `recoRWs6nN1hsPZ2d`) |

## Invoices fields
| Field | ID | Type |
|---|---|---|
| title (primary) | fldttRfmFHNGP6vgY | text |
| invoice_file | fld3JMzc8gRZFRqKB | attachments |
| invoice_date | fldhjYGQtV0lgal0v | date |
| invoice_number | fldi5FsYSsrMkDAB0 | text |
| doc_type | fldTHmvAKzolqz7nd | select |
| total_amount | fldasYGFzU1pzNt6C | number |
| vat_amount | fldGnmL9akXuR0tPE | number |
| currency | fldUngLJoryiZsxgS | select |
| category | fld2kFWdIE7ACvtme | select |
| status | fldPdg2m4HNxmx0ox | select |
| review_reason | fldOg1k5zfd5nXP1G | long text |
| notes | fldh4KMA1ThtTYwFf | long text |
| file_name | fldgJJKZztoVqKTCb | text |
| file_status | fldcNN6SImB5byZuU | select |
| source | fld9uhbNExvPnEwD9 | select |
| gmail_link | fldaOYHxLaNCs9muc | url |
| extracted_supplier_name | fldSgYQANSLhl593W | text |
| extracted_tax_id | fldilQqzN01mOS8tn | text |
| extracted_date | fldPqH8RzyR5bi0Kj | text |
| extracted_amount | fldIc9PhKAXFYkAJI | number |
| confidence_min | fldEfRnKfzCnMEkVr | number |
| edited_by_human | fldZ8dKrKIgPQdMyT | checkbox |
| deleted_reason | fldmlOwjcbzhDLCcS | select |
| dedup_key | fldrKHi8VMbUindlN | text |
| message_id | fldAZawhgwBXEVnrf | text |
| run_id | fldDGZgPD9X0cCyES | text |
| model_version | flduxy756ezG5fVa3 | text |
| supplier | fldpx6YoSB5DuhP3b | link → Suppliers |
| year_month | fldG4DHD2re1fFPQs | formula |
| year | fld8gaQ6f7h8naeAI | formula |
| ingested_at | fldtbHqUgNNQcOUSP | created time |
| last_modified_at / _by | fldbHTH5boNAlvSw8 / fldbOy1EoBgRV6Rpa | auto |

## Suppliers fields
supplier_name `fldsO2tWOXc5e1AEi`, tax_id `fldwFxMHbeiqbaapf`, sender_emails `fld28OEoxMbhvShQe`,
aliases `fldXS8YD15yz2wR5C`, default_category `fldN9V0lC37euVimn`, currency `fldJqjHg2BMPQ8j4v`,
invoices (link back) `fldHpkOGSt6BkXxao`, invoice_count `fldUxhQnAQvgp5U5u`, avg_amount `fldqiCweLSUh0HjKq`,
total_spend `fld020eTZ6J4K5uuf`, last_seen `flddjQVXOFEjO5ifZ` — count/rollups exclude status נמחק and כפילות.

## Runs fields
run_id `fldgdPCxVDACgVCSj`, started_at `fldohcCKbvRmZYjYX`, emails_scanned `fldHKNzhAec760OH4`,
invoices_ingested `fldL0yVaMI5Ew2gPT`, needs_review `fld46SAxB9nVEaPSg`, duplicates `fldxLU8lY09kjcuJS`,
skipped `fldHcJ56cx11j9g63`, errors `fldnsexg7nmLn4W8A`, notes `fldgGGmBtgQ0RHNn2`.

## State fields
key `fld32xZNIb65SrCTE`, last_run_at `fldqBRwBYIkqvpQC2`.

Seed data: one known supplier (fictional "נטקום תקשורת בע\"מ", tax id 514738293) so the supplier memory has a hit in the test.

## Interface "ניהול חשבוניות" `pbdxXa8cq09XToW1T` (published)
| Page | ID | What |
|---|---|---|
| סקירה | pagYnj6F9b99hHAyW | dashboard: totals ₪, VAT, count, review count, by month, by category, by supplier, recent list |
| לבדיקה | pagcju6WBBNiJ2TeX | record review: status ∈ {לבדיקה, כפילות}, file thumbnail + editable fields |
| ארכיון | pagCmJR6WsuRs6IMw | list grouped by year → year_month, excludes נמחק, sum per group |
| נמחקו | pagOdD4peQ3UuFQ4g | soft-deleted records, restore by setting status back |
| בריאות הסוכן | pagaafa6gP2YDHJIc | Runs grid |
| Invoice Detail (record page) | pagKPXk25HFJMGCxo | file preview, editable business fields, read-only extraction group |
| הוספת חשבונית (standalone form) | pagn710L6MiyN7R1v | unpublished draft — publish from the form builder |

## Airtable automations (drafts — must be turned on in the Airtable UI)
- A0 `wflvzsKncAuolE8jn` — record created without `source` (form/manual) → source=ידני, status=לבדיקה, reason.
- A1 `wfljVeQBjdLhCcxoW` — a business field changed → edited_by_human = ✓.
