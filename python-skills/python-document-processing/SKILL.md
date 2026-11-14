---
name: python-document-processing
description: Use when generating or extracting content from documents and reports. Covers PDF generation and extraction, Office formats (openpyxl/python-docx), report templating. Not for data formats like JSON/CSV (see python-data-serialization), web content extraction (see python-web-scraping).
---

# Python Document Processing

## Scope
In: PDF generation and extraction, Office formats (openpyxl, python-docx), report templating, font/output hygiene.
Out (see other skills): JSON/CSV/XML → python-data-serialization; web pages → python-web-scraping; storing/delivering files → python-file-and-object-storage; pre-report tabular shaping → python-data-processing.

## Workflow
1. **Choose the generation route by deliverable** (table below): HTML template → weasyprint for layout-rich PDFs (print CSS: `@page`, page-break rules); reportlab for programmatic drawing and strict pagination; docx templates (docxtpl/python-docx) when the client must edit the result; openpyxl for spreadsheets.
2. **Templates are files with typed contexts.** A pydantic model is the render context; business values are precomputed, templates stay presentational; no string-concatenated HTML. Rendering is golden-file tested: normalized-PDF hash or extracted-text diff for docx.
3. **PDF hygiene:** embed fonts (ship them in the container) — missing glyphs render as tofu; fix metadata/`creationDate` when byte-reproducible output matters; PDF/A for archival deliverables; every generated PDF is text-extractable in tests (proves it rendered).
4. **Extraction by tool:** `pypdf` for structure (split/merge, metadata, forms); `pdfplumber` for positioned text and tables. Extracted content is untrusted input — validate types and sizes, never eval. Scanned PDFs are OCR territory (pytesseract/ocrmypdf) — budget them as a separate cost class.
5. **openpyxl gotchas, handled:** `write_only=True` for big writes, `read_only=True` for big reads; dates are formatted numbers — set explicit number formats, never write date strings; formulas are stored, not evaluated (`data_only=True` reads cached values, `None` if Excel never opened the file). xlsx as pure data exchange is a smell — CSV unless formatting is the deliverable (see python-data-serialization).
6. **python-docx:** styles over direct formatting; author templates with named placeholder styles so branding lives in the template, not code.
7. **Big reports are background work** (see python-background-jobs): enqueue, render to a temp file, publish atomically (see python-file-and-object-storage). Never render a 200-page document inside a request handler.
8. **Verify**: golden-file test per document type; round-trip test (generate → extract → compare against the context); one real-world sample per type kept as a regression fixture.

## Generation routes
| Deliverable | Route |
|---|---|
| Branded PDF report, HTML-literate team | template + weasyprint |
| Programmatic drawing, strict pagination | reportlab |
| Editable Word deliverable | docx template + docxtpl |
| Spreadsheet with formatting/formulas | openpyxl (write-only for bulk) |

## Template rendering
```python
def render_invoice(ctx: InvoiceContext) -> bytes:      # ctx: pydantic model
    html = INVOICE_TMPL.render(ctx.to_template())      # Jinja2 file template
    return weasyprint.HTML(string=html, base_url=ASSETS).write_pdf()  # fonts via CSS
```

## Golden-file test
```python
def test_invoice_pdf(context_model):
    pdf = render_invoice(context_model)
    assert sha256(normalize(pdf)) == GOLDEN_HASH        # fonts embedded, dates fixed
    assert "Total due" in extract_text(pdf)[:5000]     # rendered, not blank
```

## Round-trip extraction test
```python
rows = extract_table(FIXTURE_PDF)                       # pdfplumber → typed rows
assert [InvoiceRow.model_validate(r) for r in rows]     # untrusted input validated
```

## Rules
- No string-concatenated documents; templates are files with typed contexts.
- Fonts embedded in every PDF path; output deterministic where bytes matter.
- Extraction output treated as untrusted: validated, sized, never executed.
- Bulk xlsx writes use write-only mode; number formats explicit; formula reads use `data_only` awareness.
- Large documents render in background jobs, published atomically.

## Done when
- Golden-file and round-trip tests pass for every document type produced or consumed.
- Fixture PDFs show no missing glyphs; generation is deterministic where required.
- Bulk paths use streaming modes; no request-handler rendering of large docs.
- Real-world regression samples stored per document type.
