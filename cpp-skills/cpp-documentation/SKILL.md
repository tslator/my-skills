---
name: cpp-documentation
description: Use when writing and maintaining C++ project and API documentation. Covers Doxygen configuration and doc-comment conventions, architecture notes and ADRs, build and usage instructions, executable examples and doc-tested snippets, header documentation strategy, generated-reference publishing. Not for HTTP API contracts (out of scope for this area), changelog and release notes (see cpp-release-and-deployment), style rules (see cpp-coding-standards-and-safety).
---

# Documentation

## Scope
In: Doxygen configuration and doc-comment conventions, architecture notes and ADRs, build and usage instructions, executable examples and doc-tested snippets, header documentation strategy, and publishing generated references.
Out (see other skills): changelog and release notes → cpp-release-and-deployment; coding style rules → cpp-coding-standards-and-safety; what the interface promises (ownership, error contracts) → cpp-api-and-library-design; pipeline layout → cpp-ci-cd; HTTP API contracts → out of scope for this area.

## Workflow
1. **Assign one source of truth per audience**: API consumers read the generated reference from public headers, users read README plus tutorials, maintainers read ADRs. Decide per fact whether it is generated or hand-written; never duplicate a fact in both, because one copy will rot.
2. **Configure Doxygen** from the block below with warnings escalated to errors; a docs build that emits warnings silently drops content.
3. **Document declarations, never definitions**: doc comments live on the declaration in the public header; the `.cpp` gets implementer notes only. A symbol with no public header is internal → wrap it in `@cond`.
4. **Apply the doc-comment convention** (below) to every public symbol; state ownership, lifetime, and thread-safety explicitly because C++ consumers cannot infer them from a signature.
5. **Make examples executable**: every snippet in docs and doc comments is compiled by CI (table below). Untested examples rot within two releases.
6. **Write an ADR when a decision is hard to reverse or cross-cutting** (wire format, ABI strategy, dependency choice, standard floor). ADRs are append-only: supersede with a new file, never edit an accepted one.
7. **Publish the reference** from CI on tag builds; pin the Doxygen version so generated HTML diffs are reviewable; pipeline wiring → cpp-ci-cd.
8. **Verify**: docs build with zero warnings, every public symbol is documented or explicitly `@cond`, every snippet compiles, every internal link resolves.

## Doxygen configuration
```ini
# Doxyfile essentials — everything else stays at default
PROJECT_NAME         = "foo"
INPUT                = include/foo docs
RECURSIVE            = YES
WARNINGS             = YES
WARN_IF_UNDOCUMENTED = YES
WARN_IF_DOC_ERROR    = YES
WARN_NO_PARAMDOC     = YES
FAIL_ON_WARNINGS     = YES
EXTRACT_ALL          = NO
JAVADOC_AUTOBRIEF    = YES
MARKDOWN_SUPPORT     = YES
GENERATE_HTML        = YES
HTML_OUTPUT          = api
GENERATE_TAGFILE     = foo.tag
```
`EXTRACT_ALL = NO` is what makes `WARN_IF_UNDOCUMENTED` meaningful: undocumented public symbols become build failures instead of silent stubs.

## Doc-comment convention
```cpp
namespace foo {
/**
 * @brief Bounded LRU cache; not thread-safe.
 * @tparam K key type; must be copyable and hashable.
 * @tparam V value type; moved in and out, never copied.
 * @param capacity maximum entries; must be > 0.
 * @note The cache holds the only reference to V. get() returns a copy;
 *       insert() evicts the least-recently-used entry when full.
 * @throws std::invalid_argument if capacity == 0.
 * @complexity O(1) amortized for get() and insert().
 */
template <class K, class V> class LruCache {
public:
  /** @brief Insert or overwrite @p value; caller keeps no ownership. */
  void insert(K key, V value);
  /** @brief Copy of the value, or std::nullopt when absent. */
  [[nodiscard]] std::optional<V> get(const K &key) const;
};
} // namespace foo
```
| Tag | When required |
|---|---|
| `@brief` | every public symbol, one sentence, imperative mood |
| `@tparam` | every template parameter, stating the constraint, not the concept name alone |
| `@param` / `@return` | every function whose contract is not obvious from types |
| `@note` ownership and lifetime | whenever a signature involves pointers, references, or spans |
| `@throws` | every checked failure path, matching the error contract |
| `@deprecated` | every symbol named in a deprecation release note |

## Doc-tested examples and ADRs
| Mechanism | Use it for | How it fails CI |
|---|---|---|
| `examples/` built by the build system | end-to-end usage a user copies | compile error on any example |
| doctest or Catch2 `TEST_CASE` extracted from docs | snippets inside doc comments | snippet extracted and compiled as a test |
| `@code{.cpp}` blocks compiled by a script | tutorial prose | script exits nonzero on compile failure |
| `#include` check per header | header self-containment | standalone TU per public header |
ADR layout: `docs/adr/NNNN-title.md`, numbered, never reused.
```markdown
# NNN. <Decision title>
Status: accepted | superseded by NNN
Context: the forces and the constraint that made this a decision.
Decision: one paragraph, active voice.
Consequences: what becomes easy, what becomes impossible, follow-up work.
```

## Rules
- Never document a definition in a `.cpp` when a public declaration exists; the declaration is the contract.
- Never leave a public header symbol undocumented; document it or mark it `@cond`, no silent gaps.
- Never let the docs build pass with warnings; `FAIL_ON_WARNINGS` stays on in CI.
- Never ship a snippet that CI does not compile; delete it or wire it into doc-testing.
- Never edit an accepted ADR; write a new one and mark the old one superseded.
- Never state ownership, lifetime, or thread-safety in prose only where a doc tag can carry it.
- Prefer README build instructions copy-pasteable from a fresh clone over prose that assumes a warm environment.
- Never duplicate a header fact in a hand-written page; link to the generated reference instead.

## Done when
- The docs build exits 0 with `FAIL_ON_WARNINGS = YES` and zero warnings.
- Every symbol in a public header is documented or inside `@cond`; `WARN_IF_UNDOCUMENTED` reports nothing.
- Every documented snippet compiles in CI, and each public header compiles standalone.
- `docs/adr/` exists with the template and one file per hard-to-reverse decision, each with a status line.
- README build and usage commands succeed verbatim in a clean container.
- The generated reference is published from a tag build with a pinned Doxygen version.
