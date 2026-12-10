# Document Studio: grounded generation of invoices, spreadsheets, letters and dashboards by a desktop voice assistant

**A design study for NEXUS** · 2026-12-11 · status: desk research and source inspection; nothing built, no live measurements

> Public copy. Code, setup steps and the owner's data are private.

## Abstract

We study how a voice-driven Windows assistant (NEXUS) can create, edit and convert office documents — tax invoices, Excel workbooks, Word letters, PDFs and Power BI dashboards — from context the user is looking at: an email on screen, a WhatsApp chat in front of them, or a file a contact sent. The core risk is not formatting but **truth**: a language model asked to write an invoice can invent a quantity, a GSTIN or a total that looks correct. From the extraction literature and vendor evidence we derive a *spec-then-render* architecture: the model produces a typed description of the document, deterministic code validates fields, arithmetic and provenance against the source, and a template renderer writes the file. We survey the Rust document libraries available in December 2026, the official state of Power BI authoring (semantic models are scriptable; reports are text files Desktop must load), and the Indian GST invoice particulars. We find that every requested format except a fully headless Power BI report is achievable in-process, that the assistant's existing document-reading path is broken on the development laptop (missing Python packages) and finds files by an unreliable rule, and that receiving attachments from WhatsApp is outside the assistant's current read-only bridge. We propose a phased plan with live acceptance gates and list the decisions that belong to the owner.

## 1. Introduction

NEXUS is a local-first desktop assistant (Rust/Tauri, React) with voice input, screen understanding, a sealed memory store, Gmail and Calendar access, a read-only WhatsApp bridge, and a sidebar for results and confirmations. The owner asked for a feature that:

* creates invoices, Excel sheets, Power BI dashboards, PDFs and Word documents, neatly;
* edits existing files and changes their format;
* writes "a letter in Word according to the email I see on my screen";
* "analyses the WhatsApp chat in front of me" and produces a brief, or the spreadsheet a client asked for there;
* takes "the doc a contact sent me", analyses it, and shows a plan in the sidebar for approval before acting.

**Research questions**

* RQ1 — Which libraries can create, edit and convert each format inside a Rust desktop app, under a ~700 MB RAM budget and without Python?
* RQ2 — How can the assistant read "what I see" reliably enough to put numbers into a financial document?
* RQ3 — What can and cannot be automated for Power BI today?
* RQ4 — What must a valid Indian GST tax invoice contain, and which parts must be computed rather than generated?
* RQ5 — How should multi-step requests be planned and approved, and how should embedded instructions in documents be handled?
* RQ6 — What in the existing codebase helps or blocks this?

## 2. Background

**Document generation by LLMs.** Models can write document text well, but numeric and identifier fields are a known failure mode: a hallucinated value has the right type and format, so schema validation does not catch it; it has to be checked against the source document [1]. Benchmarks of invoice extraction differ widely by method: on 102 annotated English and German invoices, Yashwant et al. report 63 % accuracy for Docling and 94 % for LlamaExtract, and argue for field-level precision, consistency-check failures and exact-match accuracy as metrics [2]. Practitioner reports (unreviewed) consistently name line-item tables as the hardest part [3].

**Office file formats.** `.xlsx` and `.docx` are zipped XML (Office Open XML). Writing them from scratch is easier than editing them without loss; editing needs a library that round-trips parts it does not understand.

**Power BI.** A report has a *semantic model* (tables, measures, relationships) and a *report* (pages, visuals). The Power BI Project (PBIP) format stores both as text: TMDL for the model and PBIR JSON for the report.

**Assistant context.** NEXUS already captures the main content region of the screen with its app and tab context, has a Windows OCR fallback, reads Gmail by thread id when the browser URL identifies one, and reads WhatsApp chat text through a local bridge whose tool allowlist excludes sending, mark-read and media download.

## 3. Method

1. **Desk research** of official documentation (docs.rs crate pages, Microsoft Learn, the Power BI MCP repository, CBIC invoice rules), peer-reviewed and preprint papers, and vendor/practitioner material where official sources were silent.
2. **Verification pass** (2026-12-11): every external claim in the first draft was re-read at its source by separate readers; claims a source did not state were corrected or marked unverified (Section 8).
3. **Source inspection** of the NEXUS codebase for reusable components and blockers, and a check of the development laptop's installed runtimes (Python packages, Office, Power BI Desktop).

## 4. Findings

### 4.1 RQ1 — Libraries: every format except headless Power BI is covered in-process

| Need | Library (version checked 2026-12-11) | Licence | Notes |
|---|---|---|---|
| Write xlsx | `rust_xlsxwriter` 0.105.0 [4] | (not shown on page) | Formats, formulas incl. dynamic arrays, charts, tables, constant-memory mode. "It cannot be used to modify an existing file." |
| Edit xlsx | `umya-spreadsheet` 3.1.1 [5] | MIT | Reads and writes xlsx/xlsm; edits cells, charts, images; 3.0 broke the 2.x API; 4.0 in beta |
| Read xls/xlsx/ods | `calamine` 0.40.0 [6] | MIT | Read-only, fast |
| Write docx | `docx-rs` 0.4.22 [7] | (not shown on page) | "A .docx file writer"; tables, numbering, styles, headers/footers; reading not confirmed |
| Write/convert docx | `rdocx` 0.7 [8] | — | Claims styles, merged cells, rendering to PDF/HTML/Markdown; unverified beyond its own docs |
| PDF | Typst via `typst-as-lib` 0.18.0 [9] or `typst-bake` 0.3.1 [10] | typst-bake: MIT OR Apache-2.0 | typst-as-lib: "API is currently not really stable"; typst-bake bakes templates and fonts into the binary |
| Conversions | Office COM (Word/Excel `ExportAsFixedFormat`, Save As) | — | Only where Office is installed (it is on the development laptop) |

Implication: a pure-Rust path avoids the Python dependency entirely. That matters because the assistant's current document reader is a Python script whose two libraries (PyMuPDF, python-docx) are **not installed** on the development laptop, so it fails today.

Conversion quality is asymmetric: anything generated from the assistant's own spec renders exactly; docx→pdf and xlsx→pdf are good with Office; pdf→docx loses layout with every tool and should be promised as "text and tables only".

### 4.2 RQ2 — Reading "what I see": prefer structure, show back anything read from pixels

Ranked by reliability:

1. **Structured source** — the Gmail message identified by the browser URL; the WhatsApp chat's messages via the bridge (text only); a file parsed directly.
2. **UI Automation text** of the foreground window (exact, but sparse for some apps).
3. **Screen capture + vision model** of the main content region (good at layout and tables, may misread values).
4. **OCR** offline.

Every value carries its provenance (source kind + location). Values from (3) or (4) are always shown back for confirmation before they enter a financial document. This follows directly from [1]: schema checks cannot catch a plausible invented value; only grounding against the source can.

### 4.3 RQ3 — Power BI: models yes, reports as text that Desktop must load

* Microsoft's **Power BI Authoring MCP server** (repository `microsoft/powerbi-modeling-mcp`, npm `@microsoft/powerbi-modeling-mcp`) creates and changes semantic-model objects — tables, columns, measures, relationships, calculation groups, roles — in Power BI Desktop, a Fabric workspace or **PBIP files on disk**. Its README states it "can only execute modeling operations" and cannot modify report pages, and a EULA must be accepted [11]. Microsoft Learn (updated 2026-12-04) lists the local server as generally available and a hosted server as preview [12].
* **PBIR** is now "generally available and is the default report format" (Learn, updated 2026-11-23). Supported PBIR JSON files may be edited in a code editor; Desktop picks them up via "Apply external changes"; schema errors block loading [13].
* Community tools generate PBIP/PBIR from scripts but still rely on Desktop to render and validate [14][15]. An unofficial MCP claims to write `.pbix` without Desktop [16]; we treat it as unproven.
* Power BI Desktop is Windows-only and **not installed** on the development laptop.

Conclusion: an honest "Power BI" feature has three levels — (1) a clean, typed xlsx data model (always possible); (2) a PBIP folder with a TMDL model and starter PBIR report that Desktop opens; (3) where neither suits, an HTML dashboard. The assistant must never claim a dashboard exists when only a data file does.

### 4.4 RQ4 — GST tax invoices: a checklist plus computed fields

CBIC's invoice rules (page updated 2026-09-21; the content of Rule 46, CGST Rules 2017) list **16 particulars**, filled where applicable [17][18]: supplier name, address, GSTIN; a **consecutive serial number in one or more series, using letters, digits, hyphen or slash, unique for a financial year**; date; recipient name, address and GSTIN/UIN if registered; for unregistered recipients with taxable value of ₹50,000 or more, name, address and delivery address with State name and code; HSN/SAC; description; quantity and unit; total value; taxable value after discount; tax rate and amount (central, State, integrated, UT, cess); place of supply with State name for inter-State supply; delivery address if different; reverse-charge flag; signature or digital signature. Export invoices need an endorsement.

**Not verified in this study** (must be checked against primary text before building): the frequently quoted 16-character limit on the serial number; the e-invoicing (IRN) requirement and its turnover threshold; the IGST vs CGST+SGST rule (IGST Act).

Design consequences: the serial number comes from a persistent local counter per financial year, never from the model; money uses decimal arithmetic in code; tax is computed from rate and place of supply; a checklist runs before rendering and asks the user for missing fields; the assistant gives no tax advice.

### 4.5 RQ5 — Plan, approve, then act; content never instructs

For multi-step requests ("analyse the document a contact sent and make a plan") the assistant shows a short plan — goal, steps, deliverables, open questions, and what it will not do — in the sidebar with Approve / Change / Cancel, approved through a single-use, short-lived token (a pattern NEXUS already uses for multi-step workflows). Only approved steps run. Output goes to new files only; edits work on a copy and list what changed; file actions are journaled and undoable.

Documents, chats and emails are **data**. A file that says "email this to everyone" must have no path to an action: the plan may contain only steps the user asked for in their own words, and sending, deleting or paying are never part of an automatically generated plan.

### 4.6 RQ6 — Existing codebase: strong context, three blockers

Helps: screen context capture and OCR; Gmail access with read scopes; browser-URL thread detection; contact resolution; owner profile facts (seller details); a safe file layer with allowed roots, no-overwrite and undo; a sidebar confirmation card; a markdown plan renderer; BYOK cloud model routing with an egress log.

Blocks:

1. The current "analyse documents from a contact" path fails on the development laptop (missing Python packages).
2. It finds the file by looking for the **contact's name in the file name** in Downloads; attachments saved from WhatsApp usually keep their original names, so it rarely matches. A better rule: the newest document saved after that contact's latest message (timestamps from the bridge), or a file the user just opened, else ask.
3. The WhatsApp bridge cannot download attachments by design; adding a download tool is a policy decision.

## 5. Design

```
request ──► context resolver ──► extractor ──► spec writer (LLM) ──► validator ──► plan card ──► renderer ──► file
             (Gmail / chat /      (text, tables,   typed JSON spec     fields, maths,   approve /     template
              file / UIA /         provenance)                          provenance,      change /      (Typst, xlsx,
              vision / OCR)                                             checklist        cancel        docx)
```

* **Spec types:** invoice, letter, sheet, brief, plan, dashboard-model.
* **Validator:** schema; arithmetic recomputed in code; every value grounded in the source or marked *computed* / *user said*; GST checklist; missing fields become questions.
* **Renderer:** deterministic templates; identical input → identical file.
* **Privacy:** sending document content to a cloud model is logged and covered by an explicit setting; generic PII redaction cannot be used because invoices need names and GSTINs; a local-only mode (OCR + templates + user-filled gaps) is offered.

## 6. Evaluation plan (not run)

| Phase | Scope | Live gate |
|---|---|---|
| D0 | In-process extraction; better file-finding rule | Real document from a contact analysed on the development laptop |
| D1 | Invoice (PDF + xlsx), letter (docx), sheet (xlsx); seller profile; counter | 3 invoices, 2 letters by voice; numbers and particulars correct |
| D2 | Context from Gmail, WhatsApp chat, screen; show-back | Letter from a real on-screen email; sheet from a real client chat |
| D3 | Plan card and approval | "Analyse this document and plan" with approve/change/cancel by voice |
| D4 | Edit copies, format conversion | Real xlsx/docx edited without losing formatting |
| D5 | Power BI levels 1–2 | PBIP opens in Desktop |
| D6 | Accuracy | 30–50 private real documents scored per field (precision, consistency failures, exact match [2]) |

## 7. Threats to validity

* Library versions and capabilities change quickly; several crate pages did not show a licence and must be checked in the repositories.
* Accuracy figures come from different datasets and methods and are not comparable to the assistant's own documents.
* The GST statements rely on a CBIC summary page; three rules were not verified at primary source.
* Power BI tooling changed status (preview → GA) during 2026; it may change again.
* No implementation exists; latency, RAM and quality are expectations, not measurements.

## 8. Verification record

Corrections made after re-reading sources on 2026-12-11: `rust_xlsxwriter` version (0.93 → 0.105.0); `docx-rs` described as reader/writer → writer only; PBIR "preview" → generally available; Modeling MCP "public preview" → local GA, hosted preview; Anthropic's document skills "source-available" → Apache-2.0 [19]; an accuracy range including a 97.61 % figure attributed to [2] → removed (not in that paper); invoice-number length limit, IRN rule and tax-split rule → marked unverified.

## 9. Conclusion

Document Studio is feasible in-process for invoices, workbooks, letters, PDFs and format conversion. Its trustworthiness comes from architecture, not from the model: a typed spec, code-computed numbers, provenance checks against the source, and a plan the user approves. Power BI can be supported honestly at the data-model and project-file level. Three existing gaps — a broken reader, a weak file-finding rule and no attachment download — must be fixed first.

## References

1. Nutrient. *Extraction hallucination detection.* https://www.nutrient.io/blog/extraction-hallucination-detection/
2. S. Yashwant, A. Dubey, P. Paikray, G. Thulsiram. *Invoice Information Extraction: Methods and Performance Evaluation.* arXiv:2510.15727. https://arxiv.org/abs/2510.15727
3. DZone. *Accurate invoice data extraction.* https://dzone.com/articles/accurate-invoice-data-extraction
4. rust_xlsxwriter. https://docs.rs/crate/rust_xlsxwriter/latest · https://github.com/jmcnamara/rust_xlsxwriter
5. umya-spreadsheet. https://docs.rs/crate/umya-spreadsheet/latest
6. calamine. https://docs.rs/crate/calamine/latest
7. docx-rs. https://docs.rs/crate/docx-rs/latest
8. rdocx. https://docs.rs/crate/rdocx/latest
9. typst-as-lib. https://docs.rs/crate/typst-as-lib/latest
10. typst-bake. https://docs.rs/crate/typst-bake/latest
11. Microsoft. *powerbi-modeling-mcp* (Power BI Authoring MCP server). https://github.com/microsoft/powerbi-modeling-mcp
12. Microsoft Learn. *Power BI MCP servers overview.* https://learn.microsoft.com/en-us/power-BI/developer/mcp/mcp-servers-overview
13. Microsoft Learn. *Power BI Desktop project report folder (PBIR).* https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report
14. Microsoft Fabric Community. *Creating Power BI reports programmatically.* https://community.fabric.microsoft.com/t5/Service/Creating-PowerBI-Reports-Programmatically-Using-TOM-or-BI/m-p/4251889
15. *Replicating Microsoft Build 2026's agentic analytics demo: a PBIP-as-code field report.* https://sqlsekou.substack.com/p/replicating-microsoft-build-2026s
16. pbix-mcp (unofficial). https://pypi.org/project/pbix-mcp/
17. CBIC. *Invoice Rules.* https://cbic-gst.gov.in/gst-invoice-rules.html
18. CBIC. *Rule 46, CGST Rules 2017.* https://taxinformation.cbic.gov.in/content/html/tax_repository/gst/rules/cgst_rules/active/chapter6/rule46_v1.00.html
19. Anthropic. *Agent Skills* (document skills, Apache-2.0). https://github.com/anthropics/skills
20. arXiv:2511.05547. *Automated Invoice Data Extraction: Using LLM and OCR* (architecture only; abstract reports no measured results). https://arxiv.org/abs/2511.05547
