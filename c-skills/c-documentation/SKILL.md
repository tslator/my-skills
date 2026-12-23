---
name: c-documentation
description: Use when documenting C code and interfaces. Covers Doxygen configuration, header-first documentation, man pages for tools, kernel-doc style for kernel code, build and porting guides, examples and error-code reference, keeping docs in review. Not for C comment authoring (see c-comment-authoring), comment cleanup reviews (see c-comment-cleanup), machine-readable API contracts in other stacks (out of scope for v1), log message design (see c-logging-and-diagnostics), ABI policy (see c-release-and-versioning).
---

# Documentation

Framing rule: **documentation that is not in the diff does not exist** — the
deliverable is docs a reviewer sees next to the code and a build that fails.

## Scope
In: Doxygen config and tags, the CI doc gate, man pages, kernel-doc, README
and porting guides, generated error-code reference.
Out (see other skills): interface design decisions → c-api-design, log wording
and levels → c-logging-and-diagnostics, ABI/soname and release-notes policy →
c-release-and-versioning, C comment authoring → c-comment-authoring, comment
cleanup reviews → c-comment-cleanup, the C ABI seam → c-language-interop
(machine-readable contracts for other stacks are out of scope for v1).

## Workflow
1. **Document in the header first**: the declaration's comment carries the
   contract — every parameter, ownership of every pointer, every return
   value including each error code, thread-safety, re-entrancy, blocking.
   The .c comment holds implementation notes only; duplication breeds drift.
2. **One dialect per tree**: Doxygen for userspace, kernel-doc for kernel code.
3. **Make the build fail on missing docs**: `WARN_IF_UNDOCUMENTED` and
   `WARN_AS_ERROR` in the Doxyfile; `make W=1` for kernel code.
4. **Gate docs in CI**: same job as the tests, warnings are errors, every
   public symbol must have a doc block.
5. **Generate the man page from the same source as `--help`**.
6. **Ship the non-reference artifacts**: README (prerequisites, exact build
   commands, one worked example), PORTING.md per release with each breaking
   change and its fix, an error-code table (code, meaning, caller action)
   generated from the header enum, examples built by CI so they cannot rot.
7. **Verify**: doxygen exits 0 with warnings on, the coverage script prints
   nothing, `mandoc -T lint` is clean, the examples build.

## Header-first contract
```c
/**
 * Open a connection to `host` on `port`.
 * @param[in]  host  NUL-terminated hostname; borrowed for the call.
 * @param[in]  port  Service port, host byte order.
 * @param[out] out   New connection; caller frees with libfoo_conn_free().
 * @retval 0       Success.
 * @retval -EINVAL host is NULL or empty.
 * @retval -ENOENT host does not resolve.
 * @note Thread-safe; blocks up to LIBFOO_TIMEOUT_MS; not re-entrant with close.
 */
int libfoo_open(const char *host, uint16_t port, libfoo_conn **out);
```
The .c file gets implementation notes only, never the contract again; the
ownership sentence lives in the same comment line as the pointer parameter.

## Doxygen
The block goes **before the declaration** as `/** ... */`, not `///` after
the definition. Tags that matter: `\brief`, `\param[in]`/`\param[in,out]`,
`\retval` per error code, `\note`, `\deprecated`, `\since`, `\ingroup`. A
`\param` naming a renamed parameter is a build warning — keep warnings on.
```
INPUT                = include/libfoo.h src
RECURSIVE            = YES
EXTRACT_ALL          = NO          # undocumented public symbol = warning
WARN_IF_UNDOCUMENTED = YES
WARN_AS_ERROR        = YES
GENERATE_XML         = YES         # CI consumes the XML index
GENERATE_LATEX       = NO          # LaTeX is slow and fragile
```

## CI doc gate
```sh
doxygen Doxyfile || exit 1   # WARN_AS_ERROR: any gap fails the build
nm -D --defined-only build/libfoo.so | awk '$2 == "T" { print $3 }' |
while read -r s; do grep -q "id=\"$s\"" docs/xml/index.xml || echo "$s"; done |
  tee build/undoc.txt; test ! -s build/undoc.txt   # undocumented = fail
```
Same job as the tests; with a version script, diff that instead of `nm`.

## Man pages for tools
Sections: 1 user command, 3 library call, 5 file format, 7 convention,
8 admin command. `--help` and the man page come from one source:
```sh
pandoc -s -t man foo.md -o foo.1                  # from structured help
./foo --help | help2man --no-info --version-string=1.2.0 ./foo > foo.1
```
Pages need `.TH FOO 1 "2026-11-23" "" "libfoo"` and `.SH NAME` starting
`foo \- one-line description`; check with `mandoc -T lint foo.1` and
`man -l ./foo.1`, install to `share/man/man1/foo.1.gz`.

## kernel-doc (kernel trees only)
A different dialect from Doxygen — do not mix them in one tree. Block
before the function, `@param` per argument, `Return:` for the result:
```c
/**
 * foo_parse() - Parse a frame from @buf.
 * @buf: frame buffer, at least FOO_HDR_LEN bytes.
 * @len: length of @buf.
 * Return: 0 on success, -EINVAL on a bad header, -ENOMEM on allocation.
 */
```
Checks: `scripts/kernel-doc -Wall`; `make W=1` and `make htmldocs` fail on
undocumented exported functions.

## Rules
- Docs change in the same commit as the interface they describe; a doc-only
  diff is reviewed as seriously as a code diff, and the reviewer checks the
  doc against the code for ownership and error codes (→ c-code-review).
- State the contract, not the implementation: "returns -EINVAL if `n` is
  not a power of two", not "checks the mask". Document every non-obvious
  invariant; delete comments that restate the code.
- Never disable `WARN_AS_ERROR`, `WARN_IF_UNDOCUMENTED`, or the coverage
  check to get a green build; never hand-maintain a generated artifact.

## Done when
- Every public symbol has a doc block; every pointer parameter states ownership.
- `doxygen` and the coverage check pass in the same CI job as the tests.
- Man pages pass `mandoc -T lint` and come from the same source as `--help`.
- README runs; examples build in CI; the error table is generated from the enum.
