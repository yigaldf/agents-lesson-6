<div dir="rtl">

# Architecture: מערכת קליטת חשבוניות אוטומטית

**מסמך משלים ל-[SPEC.md](SPEC.md).** ה-SPEC מגדיר *מה* הסוכן עושה. המסמך הזה מגדיר *איפה הוא רץ*, *מה מפעיל אותו*, *מאיפה המידע מגיע ולאן הוא הולך*, ואת כל רכיבי המערכת מסביבו: בסיס נתונים, ארכיון, ממשק ניהול ודשבורד, והתראות.

| רכיב | בחירה |
|---|---|
| פלטפורמת ריצה (הסוכן) | **Make**: תזמור, טריגרים וחיבורים |
| מודל | **Claude** דרך Anthropic API: `claude-haiku-5-5` לסיווג, `claude-sonnet-5-5` לחילוץ, `claude-opus-5-5` לניסיון שני |
| בסיס נתונים | **Airtable**: בסיס "חשבוניות" |
| ממשק ניהול + דשבורד | **Airtable Interface Designer** על אותו בסיס |
| ארכיון מסמכים | **Google Drive**: `חשבוניות/שנה/חודש` |
| מקור החשבוניות | **Gmail**: תיבה ייעודית `invoices@` |

---

## 1. תמונת המערכת

```mermaid
flowchart LR
    subgraph SRC["מקורות"]
        SUP["ספקים<br/>שולחים חשבוניות במייל"]
        OWNFWD["בעל העסק<br/>מעביר חשבונית למייל"]
    end

    subgraph GOOGLE["Google Workspace של העסק"]
        GM[("Gmail<br/>invoices@business")]
        DR[("Google Drive<br/>חשבוניות/שנה/חודש")]
    end

    subgraph AT["Airtable"]
        DB[("בסיס הנתונים<br/>Invoices | Suppliers | Runs | State")]
        UI["Interface: ממשק ניהול<br/>דשבורד, תיקון, מחיקה, הוספה"]
        AUTO["Airtable Automations<br/>על עריכה, מחיקה, הוספה"]
    end

    subgraph MAKE["Make (פלטפורמת הסוכן)"]
        S1["S1: קליטה יומית<br/>07:00"]
        S2["S2: שינוי ברשומה<br/>webhook: תיקון, מחיקה, שחזור"]
        S5["S5: הוספה ידנית<br/>webhook"]
        S3["S3: חבילה חודשית<br/>1 לחודש"]
        S4["S4: שומר ובדיקות<br/>כל שעה + שבועי"]
    end

    subgraph AI["Anthropic API"]
        HK["Haiku 5.5<br/>סיווג"]
        SN["Sonnet 5.5<br/>חילוץ"]
        OP["Opus 5.5<br/>ניסיון שני"]
    end

    subgraph PEOPLE["משתמשים"]
        OWN["בעל העסק"]
        ACC["מנהלת החשבונות"]
    end

    SUP --> GM
    OWNFWD --> GM
    S1 -- "חיפוש ושליפה" --> GM
    S1 --> HK
    S1 --> SN
    S1 -.-> OP
    S1 -- "העלאת העתק" --> DR
    S1 -- "רשומה + קישור" --> DB
    S1 -- "תווית processed" --> GM
    S1 -- "סיכום יומי" --> OWN

    OWN <--> UI
    ACC <--> UI
    UI <--> DB
    DB --> AUTO
    AUTO -- "webhook" --> S2
    AUTO -- "webhook" --> S5
    S2 -- "שינוי שם / העברת קובץ" --> DR
    S2 -- "עדכון כינויי ספק" --> DB
    S5 --> SN
    S5 -- "העלאת הקובץ שהועלה" --> DR
    S5 -- "השלמת שדות" --> DB

    S3 -- "סיכום חודש" --> ACC
    S3 --> DB
    S4 -- "last_run_at, קישורים שבורים" --> DB
    S4 -.-> OWN
```

---

## 2. מה מפעיל את הסוכן (טריגרים)

יש שני סוגי טריגרים: **זמן** (הסוכן הולך לחפש עבודה) ו**אירוע** (אדם עשה משהו בממשק והמערכת מגיבה מיד).

| # | Scenario ב-Make | טריגר | למה הטריגר הזה |
|---|---|---|---|
| S1 | **קליטה יומית** (הסוכן הראשי) | Schedule: כל יום ב-07:00, Asia/Jerusalem | בעל העסק ביקש "כל בוקר". ריצה אחת ביום אוספת את כל מה שהגיע ב-24 השעות האחרונות, וזה זול יותר מ-polling רציף. כשהוא מתחיל את היום, הנתונים כבר מעודכנים |
| S1 | אותו scenario, **הפעלה ידנית** | כפתור "הרץ עכשיו" בממשק, שמפעיל Automation שקורא ל-webhook | לבדיקות, או כשבעל העסק יודע שחשבונית דחופה הגיעה עכשיו |
| S2 | **שינוי ברשומה** | Airtable Automation: *When record updated* על השדות העסקיים או על `status`, מפעיל Webhook ב-Make | תיקון, מחיקה ושחזור צריכים להשתקף ב-Drive **מיד**: שם הקובץ, התיקייה הנכונה ותיקיית `נמחקו`. אין טעם לחכות לבוקר |
| S5 | **הוספה ידנית** | Airtable Automation: *When record created* עם `source = ידני`, מפעיל Webhook ב-Make | מי שמוסיף חשבונית בטופס מצפה לראות אותה מעובדת תוך שניות, לא מחר |
| S3 | **חבילה חודשית** | Schedule: 1 בכל חודש, 08:00 | סוגר את החודש הקודם: סיכום הוצאות ומע"מ לפי ספק וקטגוריה, ואזהרה אם נשארו רשומות `לבדיקה` |
| S4 | **שומר ריצות ובדיקות** | Schedule: כל שעה (watchdog), ופעם בשבוע (בדיקת קישורים) | Make לא מתריע מעצמו כש-scenario לא רץ, למשל כשהוא כבוי או שנגמרו ה-operations. S4 בודק ש-`State.last_run_at` עודכן ב-26 השעות האחרונות. פעם בשבוע הוא גם בודק שכל `drive_link` עדיין פתוח |

**למה לא טריגר "Watch emails" על כל מייל נכנס?** הוא היה מפעיל את הסוכן עשרות פעמים ביום, גם על מיילים שאינם חשבוניות, והיה מבזבז operations ב-Make וקריאות למודל. אין גם צורך עסקי בזמן אמת: חשבונית שנרשמת למחרת בבוקר מספיקה. אם בעתיד יהיה צורך כזה, אפשר להחליף את הטריגר של S1 בלי לשנות את שאר הזרימה, כי התוויות ב-Gmail שומרות על אידמפוטנטיות.

**איך Airtable מפעיל את Make:** ב-Airtable Automation, הפעולה היא *Run a script* שעושה `fetch` ל-URL של ה-Custom Webhook ב-Make, עם `record_id` וסוג הפעולה. ה-URL שמור כ-input של הסקריפט ולא בקוד גלוי. Make מאמת סוד משותף (header) לפני שהוא מעבד.

---

## 3. זרימת המידע: חשבונית מהמייל, מקצה לקצה

```mermaid
sequenceDiagram
    autonumber
    participant SUP as ספק
    participant GM as Gmail
    participant MK as Make (S1)
    participant HK as Claude Haiku
    participant SN as Claude Sonnet
    participant DR as Google Drive
    participant AT as Airtable
    participant OWN as בעל העסק

    SUP->>GM: מייל עם PDF של חשבונית (בכל שעה ביום)
    Note over MK: 07:00 טריגר יומי
    MK->>AT: קריאת State (last_run_at, cache תיקיות)
    MK->>GM: Search: after:last_run -label:invoices/processed
    GM-->>MK: רשימת מיילים
    loop לכל מייל
        MK->>GM: שליפת המייל והקבצים המצורפים
        MK->>HK: האם זו חשבונית? מאיזה סוג?
        HK-->>MK: doc_type = tax_invoice
        MK->>AT: Suppliers: חיפוש לפי מייל השולח
        AT-->>MK: רשומת ספק (אם מוכר)
        MK->>SN: PDF + גוף המייל + הקשר ספק
        SN-->>MK: JSON: ספק, תאריך, סכום, מע״מ, confidence
        MK->>MK: ולידציה: תאריך, סכום, מע״מ 18%, ספרת ביקורת, חריגה
        MK->>AT: Invoices: חיפוש dedup_key (כולל נמחקו)
        alt כבר קיים
            MK->>GM: תווית invoices/duplicate
        else חדש
            MK->>DR: מציאת או יצירת חשבוניות/YYYY/MM
            MK->>DR: העלאת הקובץ + appProperties
            DR-->>MK: file_id, webViewLink
            MK->>AT: Create record ב-Invoices (נקלט / לבדיקה + drive_link + קישור לספק)
            MK->>GM: תווית invoices/processed
        end
    end
    MK->>AT: Create record ב-Runs + עדכון State.last_run_at
    MK->>OWN: מייל סיכום יומי עם קישור לדף "לבדיקה" בממשק
```

### מאיפה כל פריט מידע מגיע ולאן הוא נשלח

| מידע | מקור | עובר דרך | יעד סופי |
|---|---|---|---|
| קובץ החשבונית (PDF/תמונה) | מייל מהספק, או העלאה בטופס | Make, Claude (לקריאה בלבד) | **Drive**: `חשבוניות/YYYY/MM/<שם>.pdf` |
| ספק, מספר, תאריך, סכום, מע"מ, מטבע | תוכן הקובץ, או הקלדה בטופס | Claude Sonnet (חילוץ), ולידציה ב-Make | **Airtable** › `Invoices` |
| קטגוריה | זיכרון הספקים | Make | **Airtable** › `Invoices` |
| קישור לקובץ | תשובת Drive (`webViewLink`) | Make | **Airtable** › `Invoices.drive_link` |
| קישור למייל | `message_id` מ-Gmail | Make | **Airtable** › `Invoices.gmail_link` |
| מה כבר טופל | Make | | **Gmail**: תוויות `invoices/*` |
| תיקונים, מחיקות ושחזורים | בעל העסק או מנהלת החשבונות | **Interface**, Airtable Automation, S2 | **Airtable** (שדות + היסטוריה), **Drive** (שם ותיקייה) |
| ידע מצטבר על ספקים | רשומות תקינות ותיקונים | S1, S2, rollups של Airtable | **Airtable** › `Suppliers` |
| בריאות המערכת | כל ריצה | Make | **Airtable** › `Runs`, `State` |
| סיכום יומי | `Runs` + הרשומות של היום | S1 | **מייל** לבעל העסק |
| סיכום חודשי | `Invoices` של החודש | S3 | **מייל** למנהלת החשבונות |
| דשבורד | `Invoices`, `Suppliers`, `Runs` | | **Airtable Interface** |

---

## 4. ה-scenario הראשי (S1) ברמת מודולים ב-Make

```mermaid
flowchart TD
    M1["1. Airtable › Get a record<br/>State"] --> M2["2. Gmail › Search emails<br/>שאילתה עם after: ותוויות"]
    M2 --> M3["3. Iterator: מייל"]
    M3 --> M4["4. Gmail › Iterate attachments"]
    M4 --> M5["5. Anthropic Claude: Haiku<br/>סיווג סוג מסמך"]
    M5 --> R1{"6. Router"}
    R1 -- "לא חשבונית" --> M6["Gmail › Add label: skipped"]
    R1 -- "חשבונית" --> M7["7. Airtable › Search records: Suppliers<br/>לפי מייל השולח"]
    M7 --> M8["8. Anthropic Claude: Sonnet<br/>חילוץ עם JSON schema<br/>(הקובץ כ-base64 document)"]
    M8 --> M9["9. Tools › Set variables<br/>ולידציה + dedup_key + שם קובץ + YYYY/MM"]
    M9 --> R2{"10. Router"}
    R2 -- "ולידציה נכשלה, ניסיון ראשון" --> M8b["Anthropic Claude: Opus<br/>ניסיון שני"] --> M9
    R2 -- "המשך" --> M10["11. Airtable › Search records: Invoices<br/>dedup_key"]
    M10 --> R3{"12. Router"}
    R3 -- "קיים" --> M11["Gmail › Add label: duplicate"]
    R3 -- "חדש" --> M12["13. Drive › Search: תיקיית YYYY/MM<br/>(ואם אין: Create a folder)"]
    M12 --> M13["14. Drive › Upload a file"]
    M13 --> M14b["15. Airtable › Search/Create record: Suppliers<br/>(ספק חדש נוצר כאן)"]
    M14b --> M14["16. Airtable › Create a record: Invoices<br/>כולל drive_link וקישור לספק"]
    M14 --> M16["17. Gmail › Add label: processed"]
    M16 --> AGG["18. Array aggregator: תוצאות הריצה"]
    M6 --> AGG
    M11 --> AGG
    AGG --> M17["19. Airtable › Create record: Runs + Update State"]
    M17 --> M18["20. Gmail › Send: סיכום לבעל העסק"]
```

### טיפול בשגיאות ב-Make (error handlers)

| מודול | Error handler | התנהגות |
|---|---|---|
| קריאות ל-Anthropic (5, 8) | **Break** עם 3 ניסיונות חוזרים במרווח של דקה | עומס או 429 מהמודל עוברים בלי התערבות. אם הם נכשלים סופית, המייל לא מסומן ויעובד מחר |
| Drive Upload (14) | **Break** | בלי קובץ לא יוצרים רשומה (סדר אידמפוטנטי, SPEC סעיף 10) |
| Airtable Create (15, 16) | **Break** עם ניסיונות חוזרים | 429 של Airtable (מגבלת קצב לבסיס) עובר בהמתנה. הקובץ כבר ב-Drive, ובריצה הבאה הוא יימצא לפי `appProperties` ולא יועלה שוב |
| Gmail label (17) | **Resume** | הרשומה כבר נוצרה. אם התווית נכשלה, מחר המייל יזוהה ככפילות ויקבל אותה |
| כל שגיאה סופית | **Ignore** ברמת המייל + רישום ב-aggregator | מייל אחד שנכשל לא עוצר את שאר המיילים. הוא מופיע בסיכום היומי |

הגדרות scenario: *Allow storing of incomplete executions* = כן, כדי שריצות שנעצרו יהיו גלויות ב-Make וניתנות להמשך ידני. *Sequential processing* = כן, כדי ששתי ריצות לא יכתבו במקביל.

---

## 5. בסיס הנתונים: Airtable

**למה Airtable:** בסיס נתונים אמיתי עם טיפוסי שדות (תאריך, מטבע, בחירה, קישור בין טבלאות), יחסים בין טבלאות וחישובים אוטומטיים (rollup), ועם זאת נוח לבעל עסק כמו גיליון. היתרון הגדול: **הממשק לניהול (Interface), ההרשאות, היסטוריית השינויים והאוטומציות נמצאים באותו מקום**, בלי לבנות אפליקציה נפרדת. ל-Make יש מודולים מוכנים ל-Airtable.

```mermaid
erDiagram
    SUPPLIERS ||--o{ INVOICES : "supplier (link)"
    RUNS ||--o{ INVOICES : "run_id"
    INVOICES }o--o| DRIVE_FILE : "drive_file_id"

    INVOICES {
        formula invoice_title PK "date · supplier · amount"
        date invoice_date
        link supplier FK
        text invoice_number
        select doc_type
        currency total_amount
        currency vat_amount
        select currency
        select category
        select status "ממתין, נקלט, לבדיקה, תוקן, כפילות, נמחק"
        select source "מייל או ידני"
        url drive_link
        url gmail_link
        attachment upload "זמני, רק בהוספה ידנית"
        formula year_month
        text extracted_supplier_name
        date extracted_date
        number extracted_amount
        number confidence_min
        checkbox edited_by_human
        select deleted_reason
        collaborator deleted_by
        text dedup_key
        text message_id
        text drive_file_id
        created_time ingested_at
        last_modified last_modified_at
    }
    SUPPLIERS {
        text supplier_name PK
        text tax_id
        longtext sender_emails
        longtext aliases
        select default_category
        rollup invoice_count "ללא נמחק"
        rollup avg_amount "ללא נמחק"
        rollup last_seen
        select currency
    }
    RUNS {
        autonumber run_id PK
        datetime started_at
        datetime finished_at
        number emails_scanned
        number invoices_ingested
        number needs_review
        number duplicates
        number errors
        number input_tokens
        number output_tokens
        number make_operations
    }
    STATE {
        datetime last_run_at
        text last_run_id
        longtext drive_folder_cache "JSON: YYYY/MM to folder_id"
    }
    DRIVE_FILE {
        text file_id PK
        text name
        text folder "חשבוניות/YYYY/MM"
        json appProperties "dedup_key, message_id"
    }
```

**כללי גישה לנתונים:**

| מי | איך ניגש | מה מותר |
|---|---|---|
| הסוכן (Make) | Personal Access Token, בסיס אחד | יוצר רשומות ב-`Invoices`, `Suppliers` ו-`Runs`. מעדכן `State` ושדות מערכת. **לא מוחק** ולא נוגע בשדות עסקיים של רשומה עם `edited_by_human` |
| בעל העסק, מנהלת החשבונות | **Interface בלבד** (interface-only collaborators) | צופים, מתקנים שדות עסקיים, מוחקים רכות, משחזרים ומוסיפים. לא רואים את הטבלאות הגולמיות ולא יכולים לשנות סכמה |
| בונה המערכת | Owner של הבסיס | הכול, כולל מחיקה סופית ושינוי סכמה |

**מגבלות שצריך לתכנן סביבן:** ל-Airtable יש מגבלת קצב בקשות לכל בסיס, ולכן Make כותב ברצף (Sequential processing), עם retry על 429. יש גם מגבלת רשומות לבסיס שתלויה בתוכנית. בכ-100 חשבוניות בחודש בודקים מראש שהתוכנית מספיקה, ואם לא, מעבירים שנים ישנות לבסיס ארכיון.

---

## 6. מה עושים עם הפלט

| פלט | מי צורך אותו | איך | תדירות |
|---|---|---|---|
| **רשומה ב-Airtable** | בעל העסק, מנהלת החשבונות | ממשק הניהול (סעיף 7) | שוטף |
| **העתק ב-Drive** | מנהלת החשבונות, ביקורת מס | תיקייה משותפת `חשבוניות/YYYY/MM`, מסודרת לפי חודש מע"מ. מכל רשומה יש כפתור "פתח חשבונית" | שוטף |
| **סיכום יומי** | בעל העסק | מייל ב-07:0X: כמה נקלטו, סכום, מה לבדיקה, עם קישור ישיר לדף "לבדיקה" בממשק | יומי |
| **תור "לבדיקה"** | בעל העסק | דף ייעודי בממשק (סעיף 7.2) | לפי הצורך |
| **חבילה חודשית** | מנהלת החשבונות | מייל ב-1 לחודש: סה"כ הוצאות, סה"כ מע"מ תשומות, פירוט לפי ספק, קישור לתיקיית החודש ב-Drive, ואזהרה על רשומות פתוחות | חודשי |
| **התראת תקלה** | בעל העסק (ובונה המערכת) | מייל מ-S4 | רק כשיש בעיה |

---

## 7. ממשק הניהול והדשבורד (Airtable Interface)

ממשק אחד עם 7 דפים. בעל העסק ומנהלת החשבונות נכנסים אליו מקישור, מהמחשב או מהטלפון.

```mermaid
flowchart LR
    HOME["1. סקירה<br/>דשבורד"] --> REV["2. לבדיקה<br/>תור תיקונים"]
    HOME --> ALL["3. כל החשבוניות<br/>חיפוש, עריכה, מחיקה"]
    HOME --> ADD["4. הוספת חשבונית<br/>טופס"]
    HOME --> SUPP["5. ספקים"]
    HOME --> DEL["6. נמחקו<br/>שחזור"]
    HOME --> HEALTH["7. בריאות הסוכן"]
    REV --> DETAIL["דף רשומה:<br/>עריכה + פתח חשבונית + מחק"]
    ALL --> DETAIL
```

### 7.1 סקירה (הדשבורד)

```text
┌────────────────────────────────────────────────────────────────────┐
│  הוצאות העסק        [חודש: נובמבר 2026 ▼]   [ספק ▼]  [קטגוריה ▼] │
│                                      [+ הוסף חשבונית] [הרץ עכשיו]  │
├────────────────┬────────────────┬────────────────┬─────────────────┤
│ סה"כ החודש     │ מע"מ תשומות    │ מס' חשבוניות   │ ממתינות לבדיקה  │
│ ₪ 18,420       │ ₪ 2,810        │ 47             │ 3 ⚠  ← לחיץ     │
├────────────────┴────────────────┴────────────────┴─────────────────┤
│  הוצאות לפי חודש (12 חודשים אחרונים): עמודות                       │
├──────────────────────────────────┬─────────────────────────────────┤
│  לפי קטגוריה: עמודות             │  10 הספקים הגדולים: רשימה       │
├──────────────────────────────────┴─────────────────────────────────┤
│  חריגות: חשבוניות מעל פי 2 מהממוצע של הספק (לחיצה פותחת רשומה)     │
├────────────────────────────────────────────────────────────────────┤
│  מטבע זר החודש: USD 120 · EUR 35 (לא נכלל בסה"כ בשקלים)            │
└────────────────────────────────────────────────────────────────────┘
```

| רכיב ב-Interface | מקור | חישוב או סינון |
|---|---|---|
| Number: סה"כ החודש, מע"מ | `Invoices` | Sum של `total_amount` ו-`vat_amount`, כאשר `currency = ILS` ו-`status ≠ נמחק/כפילות` |
| Number: ממתינות לבדיקה | `Invoices` | Count, כאשר `status = לבדיקה`. לחיצה מעבירה לדף 2 |
| Chart: לפי חודש | `Invoices` | X = `year_month`, Y = Sum `total_amount` |
| Chart: לפי קטגוריה | `Invoices` | קיבוץ לפי `category` |
| List: ספקים מובילים | `Suppliers` | מיון לפי סכום (rollup) |
| List: חריגות | `Invoices` | שדה formula: `total_amount > 2 × avg_amount` (lookup מהספק) |
| Filters למעלה | | חודש, ספק וקטגוריה מסננים את כל הרכיבים בדף |

**כל הסכומים בדשבורד מוציאים רשומות `נמחק` ו`כפילות`.** כך מחיקה בממשק מתעדכנת מיד בגרפים.

### 7.2 לבדיקה (תור התיקונים)

רשימה של רשומות עם `status ∈ {לבדיקה, כפילות}`, ממוינות מהישנה לחדשה. לחיצה פותחת את **דף הרשומה** (7.3). בכל שורה מוצגת **הסיבה** (למשל "ביטחון נמוך בתאריך", "סכום פי 4 מהרגיל", "קובץ מוגן", "כפילות של רשומה X") כדי שיהיה ברור מה לבדוק.

### 7.3 דף רשומה: תיקון ומחיקה

```text
┌────────────────────────────────────────────────────────────────────┐
│ 2026-11-03 · בזק בינלאומי · ₪ 249.90          סטטוס: לבדיקה        │
│ סיבה: ביטחון נמוך בתאריך (0.62)                                    │
├──────────────────────────────┬─────────────────────────────────────┤
│ תאריך חשבונית   [03/11/2026] │  [📄 פתח חשבונית ב-Drive]           │
│ ספק             [בזק ▼]      │  [✉ פתח את המייל המקורי]            │
│ מספר חשבונית    [88123    ]  │                                     │
│ סוג מסמך        [חשבונית מס▼]│  מה הסוכן חילץ (לקריאה בלבד):       │
│ סכום כולל       [249.90   ]  │  ספק: Bezeq Int                     │
│ מע"מ            [38.12    ]  │  תאריך: 11/03/2026                  │
│ מטבע            [ILS ▼]      │  סכום: 249.90                       │
│ קטגוריה         [תקשורת ▼]   │                                     │
│ הערות           [         ]  │                                     │
├──────────────────────────────┴─────────────────────────────────────┤
│  [✓ אשר]          סיבת מחיקה [בחר ▼]  [🗑 מחק חשבונית]             │
└────────────────────────────────────────────────────────────────────┘
```

| פעולה | מה רואים | מה קורה מאחורי הקלעים |
|---|---|---|
| **עריכת שדה** | השדות העסקיים ניתנים לעריכה ישירות בדף. שדות המערכת והערכים שהסוכן חילץ מוצגים לקריאה בלבד | Automation מסמן `edited_by_human`. אם השתנו תאריך, ספק או מספר, הוא קורא ל-S2, ו-S2 משנה את שם הקובץ ב-Drive ומעביר אותו לתיקיית החודש הנכון. השם שחולץ במקור נוסף ל-`aliases` של הספק |
| **✓ אשר** | כפתור | `status` הופך ל`תוקן` (אם נערך) או ל`נקלט` (אם הכול היה נכון), והרשומה יוצאת מהתור |
| **🗑 מחק חשבונית** | הכפתור פעיל רק אחרי שנבחרה **סיבת מחיקה** | `status = נמחק`, נרשמים `deleted_by` ו-`deleted_at`. Automation קורא ל-S2, שמעביר את הקובץ ל-`חשבוניות/נמחקו/YYYY`. הרשומה נעלמת מהדשבורד ומה-rollups |
| **📄 פתח חשבונית** | כפתור קישור | פותח את `drive_link` בלשונית חדשה, כדי להשוות לקובץ המקורי בזמן התיקון |

### 7.4 כל החשבוניות

רשימה עם חיפוש וסינון (חודש, ספק, קטגוריה, סטטוס, מקור). מכאן נכנסים לאותו דף רשומה (7.3), לתיקון או מחיקה של כל חשבונית, גם כזו שנקלטה בלי בעיה.

### 7.5 הוספת חשבונית ידנית (טופס)

```text
┌──────────────────────────────────────────────┐
│  הוספת חשבונית                               │
│                                              │
│  קובץ (צילום או PDF)   [ גרור קובץ לכאן ]    │
│                                              │
│  ── או מלא בעצמך (אופציונלי אם יש קובץ) ──   │
│  ספק        [בחר או הוסף ▼]                  │
│  תאריך      [__/__/____]                     │
│  סכום כולל  [______]   מטבע [ILS ▼]          │
│  מספר חשבונית [______]                       │
│  קטגוריה    [בחר ▼]                          │
│  הערות      [____________]                   │
│                                              │
│                          [ שלח ]             │
└──────────────────────────────────────────────┘
```

```mermaid
sequenceDiagram
    autonumber
    participant U as בעל העסק
    participant UI as Interface (טופס)
    participant AT as Airtable
    participant AU as Airtable Automation
    participant MK as Make (S5)
    participant SN as Claude Sonnet
    participant DR as Google Drive

    U->>UI: מעלה קובץ (ואולי ממלא שדות)
    UI->>AT: רשומה חדשה: source=ידני, status=ממתין לעיבוד
    AT->>AU: When record created
    AU->>MK: webhook (record_id)
    MK->>AT: שליפת הרשומה והקובץ מ-upload
    alt השדות ריקים
        MK->>SN: חילוץ מהקובץ
        SN-->>MK: JSON
    else השדות מולאו
        MK->>SN: חילוץ לבדיקה בלבד
        SN-->>MK: JSON להשוואה
        MK->>MK: אם יש סתירה, status=לבדיקה עם הסבר
    end
    MK->>AT: חיפוש dedup_key
    alt כפילות
        MK->>AT: status=כפילות + קישור לרשומה הקיימת
    else חדש
        MK->>DR: העלאה ל-חשבוניות/YYYY/MM
        DR-->>MK: webViewLink
        MK->>AT: drive_link, שדות, status=נקלט/לבדיקה, ריקון upload
    end
    U->>UI: רואה את הרשומה מעודכנת תוך שניות
```

אפשר גם להוסיף **רשומה בלי קובץ** (למשל הוצאה במזומן): ממלאים ספק, תאריך וסכום, והרשומה נשמרת עם `doc_type = ללא מסמך`, בלי קישור ל-Drive.

### 7.6 ספקים

רשימת הספקים עם מספר החשבוניות, הסכום הממוצע והחשבונית האחרונה, כולם rollups. אפשר לערוך את שם הספק, הקטגוריה ברירת המחדל והכינויים. כשמאחדים שני ספקים שהם אותו ספק, מעבירים את החשבוניות לספק אחד והכינויים מתמזגים.

### 7.7 נמחקו

רשימת הרשומות עם `status = נמחק`, כולל סיבה, מי מחק ומתי. כפתור **"שחזר"** מחזיר את הסטטוס ל`נקלט`, ו-S2 מחזיר את הקובץ לתיקיית החודש.

### 7.8 בריאות הסוכן (לבונה המערכת)

| רכיב | מקור | מה מראה |
|---|---|---|
| ריצות ב-30 יום | `Runs` | האם כל יום רץ, כמה נקלטו וכמה שגיאות |
| % לבדיקה לאורך זמן | `Runs` | אמור לרדת ככל שזיכרון הספקים מתמלא |
| דיוק לפי שדה | `Invoices` עם `edited_by_human` | השוואה בין `extracted_*` לערכים המתוקנים: באיזה שדה הסוכן טועה הכי הרבה |
| טוקנים ו-operations לריצה | `Runs` | עלות התפעול בפועל |

---

## 8. שינוי ברשומה (S2): תיקון, מחיקה ושחזור

```mermaid
flowchart TD
    T["Airtable Automation<br/>When record updated"] --> W["Make › Custom webhook<br/>record_id + שדות ששונו"]
    W --> G["Airtable › Get a record"]
    G --> R{"Router לפי השינוי"}
    R -- "תאריך / ספק / מספר שונו" --> E1["חישוב שם קובץ ותיקייה חדשים"]
    E1 --> E2["Drive › Move + Rename"]
    E2 --> E3["Airtable › Update: drive_link"]
    E3 --> E4["Suppliers: הוספת extracted_supplier_name ל-aliases"]
    R -- "status = נמחק" --> D1["Drive › Move ל-חשבוניות/נמחקו/YYYY"]
    R -- "status חזר מ-נמחק" --> U1["Drive › Move לתיקיית החודש"]
    R -- "שינוי בשדות אחרים בלבד" --> N["אין פעולה ב-Drive"]
```

S2 **אף פעם לא מוחק קובץ ב-Drive**, רק מעביר ומשנה שם. כך כל פעולה בממשק ניתנת לביטול.

---

## 9. גבולות אבטחה והרשאות

```mermaid
flowchart LR
    subgraph UNTRUSTED["לא אמין: נתונים חיצוניים"]
        EM["תוכן מיילים וקבצים מצורפים"]
        UP["קבצים שהועלו בטופס"]
    end
    subgraph AGENT["Make: הסוכן"]
        LLM["Claude<br/>מקבל תוכן כ-DATA בלבד<br/>מחזיר JSON לפי schema"]
        LOGIC["לוגיקה ב-Make<br/>ולידציה, הכרעה, כתיבה"]
    end
    subgraph TRUSTED["משאבי העסק"]
        G1["Gmail: read + labels בלבד"]
        G2["Drive: drive.file, תיקיית חשבוניות בלבד, בלי מחיקה"]
        G3["Airtable: token לבסיס אחד, בלי מחיקה ובלי סכמה"]
        G4["Send mail: נמען קבוע"]
    end
    subgraph HUMANS["אנשים"]
        IF["Interface בלבד<br/>עריכה, מחיקה רכה, הוספה"]
    end
    EM --> LLM
    UP --> LLM
    LLM --> LOGIC
    LOGIC --> G1
    LOGIC --> G2
    LOGIC --> G3
    LOGIC --> G4
    IF --> G3
```

- **Claude לא מפעיל כלים בעצמו בארכיטקטורה הזו.** הוא מחזיר JSON, ו-Make מחליט מה לעשות איתו. גם אם מייל או קובץ מכילים prompt injection, הגרוע ביותר שיכול לקרות הוא רשומה שגויה שתסומן `לבדיקה`. אין לו דרך לשלוח מייל לזר, למחוק משהו או לשלם.
- **מחיקה היא פעולה של אדם בלבד**, והיא רכה. לסוכן אין הרשאת מחיקה באף מערכת.
- **Webhooks:** ה-URL של כל webhook ב-Make שמור כ-input בסקריפט של ה-Automation ב-Airtable, ו-Make מאמת header סודי. Webhook שמגיע בלי הסוד נדחה.
- **חיבורים ב-Make:** OAuth של Google לחשבון של העסק (Gmail, Drive), Personal Access Token של Airtable ומפתח ה-API של Anthropic. כולם שמורים כ-Connections ב-Make, לא בטקסט של מודול.
- **הפרדת סביבות:** בסיס Airtable, תיקיית Drive ותיבת מייל של `TEST`. Scenarios נפרדים מועתקים ל-`PROD` רק אחרי שעברו את סט הבדיקה (SPEC סעיף 11).

---

## 10. הערכת היקף ועלות תפעולית

| פריט | הערכה ל-100 חשבוניות בחודש |
|---|---|
| Make operations | כ-15 לחשבונית + כ-10 לריצה, כלומר כ-1,500 + 300 ≈ **1,800 בחודש**. S2-S5 מוסיפים לפי כמות התיקונים וההוספות הידניות, בערך 5–10 לפעולה |
| קריאות Claude | 100 סיווגים (Haiku) + 100 חילוצים (Sonnet) + כ-5–10 ניסיונות שניים (Opus) + חילוץ לכל הוספה ידנית עם קובץ |
| Airtable | כ-1,200 רשומות חשבוניות בשנה + ספקים + ריצות. צריך לבדוק שהתוכנית מספיקה (SPEC סעיף 14) |
| Google Workspace | בתוך החשבון הקיים של העסק |

העלות בפועל נמדדת מטבלת `Runs` (טוקנים ו-operations לכל ריצה) ומוצגת בדף "בריאות הסוכן", כך שאפשר לראות אותה לפני שמחייבים לקוח.

---

## 11. חלופה: אותה מערכת ב-Anthropic Platform

אם בעתיד הסוכן יצטרך יותר שיקול דעת, למשל התאמה להזמנות רכש, מענה לשאלות של בעל העסק על הוצאות או טיפול בפורמטים לא מוכרים, אפשר להחליף את S1 ו-S5 בסוכן Claude שמנהל את הלולאה בעצמו:

```mermaid
flowchart LR
    CRON["Scheduled trigger<br/>07:00"] --> AG["Claude Agent<br/>Sonnet 5.5 + system prompt מה-SPEC"]
    HOOK["Webhook מ-Airtable<br/>הוספה ידנית"] --> AG
    AG <--> T1["tool: gmail_*"]
    AG <--> T2["tool: drive_*"]
    AG <--> T3["tool: airtable_* / suppliers_*"]
    AG --> T4["tool: send_owner_summary"]
    T3 --> AT[("Airtable + Interface")]
    T2 --> DR[("Google Drive")]
```

שאר המערכת לא משתנה: Airtable, הממשק, ה-Drive, האוטומציות והסיכומים נשארים אותו דבר. ההבדל הוא שהלוגיקה עוברת מ-routers ב-Make להחלטות של המודל. ההגנה היא שכל כלי (`airtable_create_invoice`, `drive_upload_invoice` וכו') אוכף בקוד את הכללים מה-SPEC: אידמפוטנטיות, אין מחיקה, אין דריסה של תיקון אנושי, נמען קבוע ו-scopes מינימליים.

</div>
