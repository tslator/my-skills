---
name: python-file-and-object-storage
description: "Use when managing local files and objects stored in external services. Covers pathlib, atomic writes, temp files, S3/blob SDK patterns, prefix listing, presigned URLs. Rule: reading bytes is storage; parsing them is serialization. Not for format parsing (see python-data-serialization), in-code handle lifecycle (see python-resource-management)."
---

# Python File and Object Storage

## Scope
In: pathlib path handling, atomic local writes, temp files, S3-compatible object client patterns, prefix design and listing, presigned URLs, retention basics.
Out (see other skills): turning bytes into structures → python-data-serialization; handle/context-manager lifecycle → python-resource-management; bucket provisioning and IAM → python-deployment; secret storage → python-application-security.

## Workflow
1. **Paths are `pathlib.Path`, never string concatenation.** Join with `/`, take roots from settings (see python-configuration-management). Any user-supplied path must be resolved and checked with `target.is_relative_to(base)` before use — traversal is the bug.
2. **Never overwrite in place — write atomically:** temp file in the *same directory* → write → `flush` + `os.fsync` → `os.replace(target)`. A crash then leaves the old file or the new one, never a half-written one.
3. **Temp files come from `tempfile`** (`TemporaryDirectory`, `NamedTemporaryFile(dir=…)`), never fixed `/tmp/name` paths that collide across processes.
4. **Design object keys as slash-delimited prefixes** encoding tenant/entity/date (`acme/2026-11-14/orders/inv-4821.csv`). Listing uses `Prefix` + `Delimiter` and **always paginates** — a single `list_objects_v2` call is a bug waiting for key #1001.
5. **Move bytes, don't swallow them:** stream uploads/downloads (spool to a temp file, don't `.read()` multi-hundreds-of-MB into memory); let the SDK multipart large uploads with checksums enabled.
6. **Presigned URLs for user-facing transfers:** uploads ≤15 min, downloads ≤5 min expiry; constrain content-type and size where the backend allows; large transfers never proxy through the app process.
7. **Publish objects atomically too:** write to a staging key, then copy/rename into the public key — readers never observe a partial object. Prefer bucket versioning/lifecycle rules for retention over app-side delete jobs.
8. **Verify**: moto/minio-backed tests cover listing (cross a pagination boundary), presigned constraints, and a killed-mid-write test proving the target is old-or-new, never partial.

## Atomic write
```python
def atomic_write(target: Path, data: bytes) -> None:
    tmp = tempfile.NamedTemporaryFile(dir=target.parent, delete=False)
    try:
        tmp.write(data); tmp.flush(); os.fsync(tmp.fileno())
        os.replace(tmp.name, target)          # atomic on POSIX and Windows
    except BaseException:
        tmp.close(); tmp.unlink(missing_ok=True); raise
```

## Paginated listing
```python
paginator = s3.get_paginator("list_objects_v2")
for page in paginator.paginate(Bucket=b, Prefix="acme/2026-11-14/", Delimiter="/"):
    for obj in page.get("Contents", []):
        yield obj["Key"]
```

## Presigned upload
```python
url = s3.generate_presigned_url(
    "put_object",
    Params={"Bucket": b, "Key": key, "ContentType": "text/csv"},
    ExpiresIn=900,                            # uploads ≤ 15 min, downloads ≤ 5 min
)
```

## Rules
- No in-place overwrite of an existing file; temp + `os.replace` only.
- No user-derived path is used before an `is_relative_to` traversal check.
- No unpaginated object listings; no unbounded `.read()` of remote objects.
- Presigned URLs always carry expiry and, where supported, content-type/size constraints.
- Credentials come from the SDK default chain/environment (see python-application-security) — never code or config files.

## Done when
- Every local write in the diff goes through the atomic helper (or `os.replace` equivalent).
- Listing tests cross a pagination boundary (moto/minio fixtures); presigned flows enforce expiry and constraints.
- Traversal test proves `../../etc/passwd` style inputs are rejected.
- New code contains no `os.path` string building and no fixed `/tmp` names.
