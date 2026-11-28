"""Generate fictional sample invoices (HTML -> PDF via headless Chrome) for the agent's end-to-end test."""
import pathlib, subprocess
OUT = pathlib.Path(__file__).parent / "invoices"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INVOICES = [
    dict(file="netcom-88123", rtl=True, supplier='נטקום תקשורת בע"מ', taxid="514738293", email="billing@netcom-demo.example",
         title="חשבונית מס", number="88123", date="03/11/2026", lines=[("שירות אינטרנט עסקי – נובמבר 2026", 211.78)], vat=38.12, total=249.90, cur="₪"),
    dict(file="anan-plus-2026-0457", rtl=True, supplier='ענן פלוס בע"מ', taxid="515620474", email="invoices@ananplus-demo.example",
         title="חשבונית מס / קבלה", number="2026-0457", date="12/11/2026", lines=[("רישיון שרת ענן – רבעון 4", 1200.00), ("גיבוי מנוהל", 300.00)], vat=270.00, total=1770.00, cur="₪"),
    dict(file="cloudnova-INV-77812", rtl=False, supplier="CloudNova Inc.", taxid="", email="billing@cloudnova-demo.example",
         title="INVOICE", number="INV-77812", date="Nov 15, 2026", lines=[("Compute usage – November 2026", 84.12)], vat=0.0, total=84.12, cur="$"),
    dict(file="misradit-3391", rtl=True, supplier='משרדית אספקה בע"מ', taxid="517384624", email="sales@misradit-demo.example",
         title="חשבונית מס", number="3391", date="20/11/2026", lines=[("נייר צילום A4 – 10 חבילות", 312.37), ("טונר למדפסת", 230.00)], vat=97.63, total=640.00, cur="₪"),
]
def html(i):
    d = "rtl" if i["rtl"] else "ltr"
    he = i["rtl"]
    rows = "".join(f"<tr><td>{n}</td><td class=num>{i['cur']} {a:,.2f}</td></tr>" for n, a in i["lines"])
    sub = sum(a for _, a in i["lines"])
    lbl = (dict(to='לכבוד', biz='העסק לדוגמה בע"מ', tax='ע.מ./ח.פ.', no='מספר', date='תאריך', desc='תיאור', amt='סכום',
                sub='סה"כ לפני מע"מ', vat='מע"מ 18%', total='סה"כ לתשלום', note='מסמך לדוגמה לבדיקת מערכת – אינו חשבונית אמיתית')
           if he else dict(to='Bill to', biz='Demo Business Ltd.', tax='Tax ID', no='Number', date='Date', desc='Description', amt='Amount',
                sub='Subtotal', vat='VAT', total='Total due', note='Sample document for system testing – not a real invoice'))
    vat_row = f"<tr><td>{lbl['vat']}</td><td class=num>{i['cur']} {i['vat']:,.2f}</td></tr>" if i["vat"] else ""
    taxline = f"<div>{lbl['tax']}: {i['taxid']}</div>" if i["taxid"] else ""
    return f"""<!doctype html><html dir="{d}" lang="{'he' if he else 'en'}"><meta charset="utf-8"><style>
body{{font-family:Arial, sans-serif;margin:40px;color:#222}} h1{{margin:0 0 4px}} .muted{{color:#777;font-size:12px}}
table{{width:100%;border-collapse:collapse;margin-top:20px}} td,th{{border-bottom:1px solid #ddd;padding:8px;text-align:start}}
.num{{text-align:end;white-space:nowrap}} .total td{{font-weight:bold;font-size:18px;border-top:2px solid #222}}
.stamp{{margin-top:40px;padding:8px;border:2px dashed #c00;color:#c00;text-align:center}}</style>
<h1>{i['supplier']}</h1>{taxline}<div class=muted>{i['email']}</div>
<h2>{i['title']} {lbl['no']} {i['number']}</h2><div>{lbl['date']}: {i['date']}</div><div>{lbl['to']}: {lbl['biz']}</div>
<table><tr><th>{lbl['desc']}</th><th class=num>{lbl['amt']}</th></tr>{rows}
<tr><td>{lbl['sub']}</td><td class=num>{i['cur']} {sub:,.2f}</td></tr>{vat_row}
<tr class=total><td>{lbl['total']}</td><td class=num>{i['cur']} {i['total']:,.2f}</td></tr></table>
<div class=stamp>{lbl['note']}</div></html>"""
for i in INVOICES:
    h = OUT / f"{i['file']}.html"; h.write_text(html(i), encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={OUT / (i['file'] + '.pdf')}", h.as_uri()],
                   check=True, capture_output=True, timeout=60)
    h.unlink()
print(sorted(p.name for p in OUT.glob("*.pdf")))
