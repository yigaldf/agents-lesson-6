"""Build the Make blueprint for S1 – daily invoice intake (Gmail -> Claude -> Airtable).
Run: python3 agent/make/build_s1.py <anthropic_connection_id>  -> writes agent/make/s1.blueprint.json
No secrets here: connections are referenced by Make connection id only."""
import json, sys, pathlib
HERE = pathlib.Path(__file__).parent
ANTHROPIC = int(sys.argv[1]) if len(sys.argv) > 1 else 0
GMAIL, AIRTABLE = 13492034, 13492151
BASE, INV, RUNS = "appmEKzyFeTSwKeN5", "tblyDFvhUYsjbxely", "tblZO3niwFl2Y3JIc"
LABEL_DONE = "Label_55"                      # existing Gmail label "invoices-saved"
OWNER = "yigaldf@gmail.com"
QUERY = "to:yigaldf+invoices@gmail.com -label:invoices-saved newer_than:30d"
CLASSIFIER_MODEL, EXTRACTOR_MODEL = "claude-haiku-5-5", "claude-sonnet-5-5"
REVIEW_PAGE = f"https://airtable.com/{BASE}/pagcju6WBBNiJ2TeX"
prompt = lambda n: (HERE.parent / "prompts" / n).read_text(encoding="utf-8")

CLASSIFY_SCHEMA = {"type": "object", "additionalProperties": False,
    "properties": {"is_invoice": {"type": "boolean"},
                   "kind": {"type": "string", "enum": ["invoice", "receipt", "credit_note", "quote", "newsletter", "reminder_no_document", "other"]},
                   "reason": {"type": "string"}},
    "required": ["is_invoice", "kind", "reason"]}
num_or_null = {"type": ["number", "null"]}
str_or_null = {"type": ["string", "null"]}
EXTRACT_SCHEMA = {"type": "object", "additionalProperties": False,
    "properties": {
        "doc_type": {"type": "string", "enum": ["חשבונית מס", "חשבונית מס-קבלה", "קבלה", "זיכוי"]},
        "supplier_name": {"type": "string"}, "supplier_tax_id": str_or_null, "invoice_number": str_or_null,
        "invoice_date": str_or_null, "total_amount": num_or_null, "amount_before_vat": num_or_null,
        "vat_amount": num_or_null, "currency": {"type": "string", "enum": ["ILS", "USD", "EUR"]},
        "category": {"type": "string", "enum": ["תקשורת", "תוכנה וענן", "משרד", "חשמל ומים", "רכב", "שיווק", "שירותים מקצועיים", "אחר"]},
        "confidence": {"type": "object", "additionalProperties": False,
                       "properties": {"supplier": {"type": "number"}, "date": {"type": "number"}, "amount": {"type": "number"}},
                       "required": ["supplier", "date", "amount"]},
        "notes": {"type": "string"}},
    "required": ["doc_type", "supplier_name", "supplier_tax_id", "invoice_number", "invoice_date", "total_amount",
                 "amount_before_vat", "vat_amount", "currency", "category", "confidence", "notes"]}

def claude(i, model, system, schema, content, max_tokens, effort):
    return {"id": i, "module": "anthropic-claude:createAMessage", "version": 1,
            "parameters": {"__IMTCONN__": ANTHROPIC},
            "mapper": {"model": model, "effort": effort, "max_tokens": max_tokens, "temperature": 0, "system": system,
                       "messages": [{"role": "user", "inputType": "multiple", "content": content}],
                       "outputFormat": {"type": "json_schema", "schema": schema}}}
def label(i, flt=None):
    m = {"id": i, "module": "google-email:updateEmailLabels", "version": 4, "parameters": {"__IMTCONN__": GMAIL},
         "mapper": {"messageId": "{{1.id}}", "addLabels": LABEL_DONE}}
    if flt: m["filter"] = flt
    return m
cond = lambda name, a, o, b=None: {"name": name, "conditions": [[{"a": a, "o": o, **({"b": b} if b is not None else {})}]]}

E = "7"   # parsed extraction bundle
review = ("{{if(min(" + E + ".confidence.supplier; " + E + ".confidence.date; " + E + ".confidence.amount) < 0.85; \"ביטחון נמוך בחילוץ. \"; \"\")}}"
          "{{if(" + E + ".invoice_date; \"\"; \"חסר תאריך. \")}}"
          "{{if(" + E + ".total_amount; \"\"; \"חסר סכום. \")}}"
          "{{if(" + E + ".currency = \"ILS\"; if(ifempty(" + E + ".vat_amount; 0) > 0; if(abs(" + E + ".vat_amount - ifempty(" + E + ".amount_before_vat; 0) * 0.18) > 1; \"מע״מ לא תואם 18%. \"; \"\"); \"\"); \"\")}}"
          "{{if(" + E + ".currency = \"ILS\"; if(" + E + ".supplier_tax_id; \"\"; \"חסר ח.פ./ע.מ. \"); \"\")}}")
dedup = "{{ifempty(" + E + ".supplier_tax_id; \"noid\")}}|{{" + E + ".invoice_number}}|{{" + E + ".invoice_date}}"
fname = "{{" + E + ".invoice_date}}_{{" + E + ".supplier_name}}_{{ifempty(" + E + ".invoice_number; \"noid\")}}.pdf"

new_invoice_route = [
    {"id": 10, "module": "util:SetVariable2", "version": 1, "parameters": {},
     "filter": cond("חשבונית חדשה", "{{length(8.body.records)}}", "number:equal", "0"),
     "mapper": {"name": "review_reason", "scope": "roundtrip", "value": review}},
    {"id": 11, "module": "airtable:ActionCreateRecord", "version": 3, "parameters": {"__IMTCONN__": AIRTABLE},
     "mapper": {"base": BASE, "table": INV, "typecast": True, "useColumnId": True, "record": {
        "fldttRfmFHNGP6vgY": "{{" + E + ".invoice_date}} · {{" + E + ".supplier_name}} · {{" + E + ".total_amount}} {{" + E + ".currency}}",
        "fldhjYGQtV0lgal0v": "{{" + E + ".invoice_date}}",
        "fldi5FsYSsrMkDAB0": "{{" + E + ".invoice_number}}",
        "fldTHmvAKzolqz7nd": "{{" + E + ".doc_type}}",
        "fldasYGFzU1pzNt6C": "{{" + E + ".total_amount}}",
        "fldGnmL9akXuR0tPE": "{{" + E + ".vat_amount}}",
        "fldUngLJoryiZsxgS": "{{" + E + ".currency}}",
        "fld2kFWdIE7ACvtme": "{{" + E + ".category}}",
        "fldPdg2m4HNxmx0ox": "{{if(10.review_reason; \"לבדיקה\"; \"נקלט\")}}",
        "fldOg1k5zfd5nXP1G": "{{10.review_reason}}",
        "fldh4KMA1ThtTYwFf": "{{" + E + ".notes}}",
        "fldgJJKZztoVqKTCb": fname,
        "fldcNN6SImB5byZuU": "חסר",
        "fld9uhbNExvPnEwD9": "מייל",
        "fldaOYHxLaNCs9muc": "https://mail.google.com/mail/u/0/#all/{{1.id}}",
        "fldSgYQANSLhl593W": "{{" + E + ".supplier_name}}",
        "fldilQqzN01mOS8tn": "{{" + E + ".supplier_tax_id}}",
        "fldPqH8RzyR5bi0Kj": "{{" + E + ".invoice_date}}",
        "fldIc9PhKAXFYkAJI": "{{" + E + ".total_amount}}",
        "fldEfRnKfzCnMEkVr": "{{min(" + E + ".confidence.supplier; " + E + ".confidence.date; " + E + ".confidence.amount)}}",
        "fldrKHi8VMbUindlN": dedup,
        "fldAZawhgwBXEVnrf": "{{1.id}}",
        "fldDGZgPD9X0cCyES": "{{formatDate(now; \"YYYY-MM-DD HH:mm\"; \"Asia/Jerusalem\")}}",
        "flduxy756ezG5fVa3": EXTRACTOR_MODEL,
        "fldpx6YoSB5DuhP3b": ["{{" + E + ".supplier_name}}"]}}},
    {"id": 12, "module": "airtable:uploadAnAttachment", "version": 3, "parameters": {"__IMTCONN__": AIRTABLE},
     "mapper": {"base": BASE, "table": INV, "id": "{{11.id}}", "columnId": "fld3JMzc8gRZFRqKB",
                "fileName": fname, "data": "{{5.data}}", "contentType": "application/pdf"}},
    {"id": 13, "module": "airtable:ActionUpdateRecords", "version": 3, "parameters": {"__IMTCONN__": AIRTABLE},
     "mapper": {"base": BASE, "table": INV, "id": "{{11.id}}", "typecast": False, "useColumnId": True,
                "record": {"fldcNN6SImB5byZuU": "תקין"}}},
    label(14),
    {"id": 15, "module": "util:TextAggregator", "version": 1, "parameters": {"feeder": 1, "rowSeparator": "\n"},
     "mapper": {"value": "<li>{{" + E + ".invoice_date}} · {{" + E + ".supplier_name}} · {{" + E + ".total_amount}} {{" + E + ".currency}} — {{if(10.review_reason; \"לבדיקה\"; \"נקלט\")}} {{10.review_reason}}</li>"}},
    {"id": 16, "module": "airtable:ActionCreateRecord", "version": 3, "parameters": {"__IMTCONN__": AIRTABLE},
     "mapper": {"base": BASE, "table": RUNS, "typecast": False, "useColumnId": True, "record": {
        "fldohcCKbvRmZYjYX": "{{now}}",
        "fldL0yVaMI5Ew2gPT": "{{length(split(15.text; newline))}}",
        "fldgGGmBtgQ0RHNn2": "{{15.text}}"}}},
    {"id": 17, "module": "google-email:sendAnEmail", "version": 4, "parameters": {"__IMTCONN__": GMAIL},
     "mapper": {"to": [OWNER], "subject": "סוכן החשבוניות: נקלטו {{length(split(15.text; newline))}} חשבוניות חדשות",
                "bodyType": "rawHtml",
                "content": "<div dir=\"rtl\"><p>בוקר טוב, אלה החשבוניות שנקלטו בריצה האחרונה:</p><ul>{{15.text}}</ul>"
                           f"<p><a href=\"{REVIEW_PAGE}\">לתור הבדיקה בממשק</a></p></div>"}},
]

flow = [
    {"id": 1, "module": "google-email:executeEmailSearchQuery", "version": 4, "parameters": {"__IMTCONN__": GMAIL},
     "mapper": {"q": QUERY, "limit": 20, "format": "full", "filterType": "gmailSearch", "includeHtmlBody": False}},
    claude(2, CLASSIFIER_MODEL, prompt("classifier.system.md"), CLASSIFY_SCHEMA,
           [{"type": "text", "text": "Subject: {{1.subject}}\nFrom: {{1.fromName}} <{{1.fromEmail}}>\nAttachments: {{join(map(1.attachments; \"fileName\"); \", \")}}\n\n{{substring(1.fullTextBody; 0; 3000)}}"}], 300, "low"),
    {"id": 3, "module": "json:ParseJSON", "version": 1, "parameters": {}, "mapper": {"json": "{{first(map(2.content; \"text\"; \"type\"; \"text\"))}}"}},
    {"id": 4, "module": "builtin:BasicRouter", "version": 1, "routes": [
        {"flow": [label(20, cond("לא חשבונית", "{{3.is_invoice}}", "boolean:equal", "false"))]},
        {"flow": [
            {"id": 5, "module": "google-email:listEmailAttachments", "version": 4, "parameters": {"__IMTCONN__": GMAIL},
             "filter": cond("זו חשבונית", "{{3.is_invoice}}", "boolean:equal", "true"),
             "mapper": {"include": "attachment", "messageId": "{{1.id}}", "returnAttachmentData": True}},
            claude(6, EXTRACTOR_MODEL, prompt("extractor.system.md"), EXTRACT_SCHEMA,
                   [{"type": "document", "pdfFileName": "{{5.filename}}", "pdfFileData": "{{5.data}}"},
                    {"type": "text", "text": "Email subject: {{1.subject}}\nEmail body:\n{{substring(1.fullTextBody; 0; 2000)}}"}], 1200, "medium"),
            {"id": 7, "module": "json:ParseJSON", "version": 1, "parameters": {}, "mapper": {"json": "{{first(map(6.content; \"text\"; \"type\"; \"text\"))}}"}},
            {"id": 8, "module": "airtable:makeApiCall", "version": 3, "parameters": {"__IMTCONN__": AIRTABLE},
             "mapper": {"url": f"v0/{BASE}/{INV}", "method": "GET",
                        "qs": [{"key": "filterByFormula", "value": "{dedup_key}='" + dedup + "'"},
                               {"key": "maxRecords", "value": "1"}]}},
            {"id": 9, "module": "builtin:BasicRouter", "version": 1, "routes": [
                {"flow": [label(30, cond("כפילות", "{{length(8.body.records)}}", "number:greater", "0"))]},
                {"flow": new_invoice_route}]}]}]}]
flow[1]["mapper"]["system"] = prompt("classifier.system.md")
# PDF-only gate on the extractor (images are a v2 item)
flow[3]["routes"][1]["flow"][1]["filter"] = cond("רק PDF", "{{5.mimeType}}", "text:contain:ci", "pdf")
bp = {"name": "S1 – סוכן קליטת חשבוניות (יומי 07:00)", "flow": flow,
      "metadata": {"version": 1, "instant": False, "scenario": {"sequential": False, "confidential": True,
                    "dataloss": False, "dlq": True, "freshVariables": False, "roundtrips": 1, "maxErrors": 3, "autoCommit": True}}}
out = HERE / "s1.blueprint.json"
out.write_text(json.dumps(bp, ensure_ascii=False, indent=1), encoding="utf-8")
print(out, len(json.dumps(bp)))
