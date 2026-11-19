---
name: web-templating
description: Use when rendering server-side HTML pages and fragments. Covers template engine selection (Jinja2, templ, handlebars, ERB), partial and fragment composition, escaping policy, template unit tests. Not for htmx swap mechanics (see web-htmx), client-side state rendering (see web-alpine-js), CSS in markup (see web-styling), Tailwind utility classes in markup (see web-tailwind).
---

# Server-Rendered Templates

## Scope
In: template engine selection, layout/partial/fragment composition, the fragment-vs-full-page response contract, escaping policy, template unit tests.
Out (see other skills): htmx attributes and swap mechanics → web-htmx; client-side state rendering → web-alpine-js; CSS in markup → web-styling; Tailwind utility classes in markup → web-tailwind; swap-target XSS review → web-frontend-security; browser-level flows → web-frontend-testing.

## Workflow
1. **Pick the engine from the backend language** (table below); never introduce a template engine foreign to the server's ecosystem.
2. **Define the composition tree**: one layout shell (`base.html`), page templates that extend it, partials for reusable fragments (rows, cards, form fields). Every partial must render standalone with its own context.
3. **Branch on HX-Request.** Each htmx-capable endpoint renders the *same* partial for htmx requests and the full shell wrapping that partial otherwise (contract below).
4. **Apply the escaping policy** (below) at engine level, not per call site.
5. **Unit-test templates**: render partials directly with fixture contexts, covering escaping edge cases and both response branches.
6. **Verify**: curl each endpoint twice — with and without `HX-Request: true` — and confirm fragment vs full-page output.

## Engine selection
| Engine | Ecosystem | Model | Escaping default | Pick when |
|---|---|---|---|---|
| Jinja2 | Python (Flask, FastAPI) | runtime compile; inheritance + macros | autoescape on for `.html`/`.xml` | Python backend; Flask default |
| templ | Go | precompiled to Go, type-checked at build | interpolation escapes; raw only via explicit raw type | Go backend; want compile-time template errors |
| handlebars | Node/JS | runtime or precompiled; logic-light | `{{ }}` escapes; `{{{ }}}` raw | same templates shared with client-side rendering |
| ERB | Ruby (Rails) | runtime compile; layouts + partials | `<%= %>` escapes; `raw`/`html_safe` raw | Rails stack |

If the stack is not listed, stay with its native engine; record the choice in the README (interactivity tier: see web-frontend-practices).

## Fragment-vs-full-page contract
The partial is the single source of truth; the shell is a wrapper, never a second copy of the markup.

```python
# Flask + Jinja2
@app.get("/comments")
def comments(post_id: int):
    ctx = {"comments": repo.comments(post_id), "post_id": post_id}
    if request.headers.get("HX-Request") == "true":
        return render_template("partials/comments.html", **ctx)
    return render_template("pages/comments.html", **ctx)  # extends base shell
```

- templ: check `r.Header.Get("HX-Request")` and render the component alone vs wrapped in the page layout.
- ERB/Rails: `render(partial: "comments/comments") if request.headers["HX-Request"] == "true"`, else the full template.
- The fragment excludes shell chrome (nav, flash); secondary targets get out-of-band swaps in the same response — mechanics in web-htmx.
- Error and no-content responses follow the web-htmx conventions (4xx error fragment, 204).

## Escaping policy
- Autoescape is on engine-wide, always; never disable it globally or per template to "fix" output.
- Every value entering a template is untrusted — including database content users authored (comments, display names, rich text).
- Escape per context: HTML body via the engine default; attributes via quoted engine output; data for `<script>` via `|tojson` (Jinja2) or the equivalent JSON helper — never string-interpolate into JS.
- Trusted rich text passes through an explicit sanitizer allowlist (e.g. bleach) before render; `|safe`, `{{{ }}}`, `raw`, `html_safe` require a sanitizer call at the same site plus a comment naming the trust source.
- Never build HTML by string concatenation or interpolation in application code and pass it to a template as markup.
- Full XSS review of swap targets and `hx-vals`: web-frontend-security.

## Template unit tests
- Render partials directly with fixture contexts — no HTTP, no browser:

```python
def test_comment_row_escapes():
    html = render_template("partials/comment_row.html",
                           comment={"body": "<script>x</script>", "author": "A"})
    assert "<script>x</script>" not in html
    assert "&lt;script&gt;" in html
```

- templ: table-test the component's `Render` into a buffer; ERB: view specs with `render partial:`.
- Required cases per partial: empty collection, one item, an XSS payload in every interpolated field, and both HX-Request branches of each endpoint (fragment contains no `<html>` tag; full page does).
- Keep these fast and in CI; browser-level swap assertions belong to web-frontend-testing.

## Rules
- Never disable autoescape globally or per template; raw output only via sanitizer plus an inline trust comment.
- Every htmx-served partial renders standalone: no shell-only variables, no markup duplicated between fragment and page.
- One template engine per project; adding a second requires written justification in the README.
- Template files hold markup only — no business logic, no data access from templates.
- Every interpolated value passes through engine escaping; HTML assembled in application code is a bug.

## Done when
- The engine choice is recorded in the project README and matches the backend ecosystem.
- Every htmx endpoint branches on `HX-Request` and both branches share one partial; verified with curl.
- Escaping tests cover an XSS payload per partial; template tests pass in CI.
- No `|safe` / `{{{ }}}` / `raw` / `html_safe` without a sanitizer call at the same site.
