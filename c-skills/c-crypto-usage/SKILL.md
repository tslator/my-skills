---
name: c-crypto-usage
description: Use when calling a cryptography library rather than implementing primitives. Covers OpenSSL, libsodium, and mbedTLS selection, random seeding, constant-time comparison, key and nonce handling, algorithm and curve choice, error handling on every call, deprecation of legacy APIs. Not for exploit mitigation flags (see c-binary-hardening), secure input handling generally (see c-secure-coding), embedded secure boot design (see c-bootloaders-and-firmware-update).
---

# Crypto Library Usage

## Scope
In: choosing and calling a crypto library — randomness, algorithm and curve policy,
nonce and key lifecycle, constant-time checks, status handling on every call.
Out (see other skills): exploit-mitigation build flags → c-binary-hardening,
untrusted-input handling → c-secure-coding, secure boot and firmware update design →
c-bootloaders-and-firmware-update, co-processor drivers → c-peripheral-drivers,
cleanup-ladder mechanics → c-error-handling.

## Workflow
1. **Never implement a primitive.** Hand-computed AES rounds, modular exponentiation,
   or hashes are a vulnerability backlog. The library choice is a maintenance
   commitment: record it in the build docs.
2. **Pick the library** with the decision rule under the table below.
3. **Freeze the algorithm set** as policy (policy table) before writing code;
   anything outside the table needs a written waiver in the repo.
4. **Wrap every call in the error convention**: check each return value, drain the
   OpenSSL error queue on failure, use the c-error-handling goto ladder to clean up.
5. **Design the key lifecycle first**: storage, id, rotation hook, zeroisation.
6. **Verify**: the deprecation-guard build compiles, the library self-test passes,
   and a test proves a reused nonce cannot ship.

## Choosing the library
| Situation | Library | Notes |
|---|---|---|
| You control both endpoints | libsodium | `crypto_aead_xchacha20poly1305_ietf_*`, `crypto_sign_*`, `randombytes_buf`; safe defaults, nothing to misconfigure |
| Must speak TLS, X.509, or CMS | OpenSSL 3.x | EVP high-level API only (`EVP_*`); low-level `RSA_*`/`EC_*` and `EVP_CIPHER_CTX_init` style calls are deprecated |
| MCU or RTOS, scarce RAM | mbedTLS | Trim `MBEDTLS_*` symbols in `mbedtls_config.h`; PSA Crypto (`psa_crypto_init`, `psa_aead_encrypt`) is the forward path |

Decision rule: libsodium when you control the protocol, OpenSSL when you must
interoperate with TLS/PKIX, mbedTLS/PSA on an MCU. One library per binary.

## Randomness
- Only `RAND_bytes` (OpenSSL), `randombytes_buf` (libsodium), or
  `psa_generate_random` (PSA). Never `rand()`, never a hand-rolled `/dev/urandom` reader.
- Check the return: `RAND_bytes` returns 0 when the DRBG is unseeded; `randombytes_buf` aborts instead.
- OpenSSL reseeds automatically after `fork` since 1.1.1; a custom DRBG or an older
  build must reseed in the child or parent and child encrypt with one stream.
- Embedded: prove the entropy source before trusting it. No HW RNG, or an
  RTC-not-set cold boot, collapses the seed; block until the TRNG is ready and fail
  the boot rather than emit predictable keys. On Linux, `getrandom` blocks until the pool initialises.

## API discipline
- Every OpenSSL call returns a status: `1` or `>0` success, `0` or negative failure.
  On failure drain the queue — `while ((e = ERR_get_error()) != 0)` — or a stale entry poisons the next failure.
- One-shot (`EVP_Cipher`) needs `out` sized `inl + EVP_MAX_BLOCK_LENGTH`; multi-part
  (`EVP_CipherInit_ex`/`EVP_CipherUpdate`/`EVP_CipherFinal_ex`) needs `inl` plus the
  tag for AEAD. Size `outl` before the call, never after.
- `EVP_CIPHER_CTX_free` zeroises and releases; pair every `_new` with a `_free` on
  every path via the ladder in c-error-handling.
- Compare MACs and tags only in constant time: `CRYPTO_memcmp`, `sodium_memcmp`,
  `timingsafe_bcmp`. `memcmp` on a tag returns on the first differing byte, and
  response timing tells an attacker how far their guess got. Compute the verdict,
  then branch exactly once; never branch on a MAC comparison twice.

```c
/* Verify a detached AEAD tag: constant time, one branch. */
if (crypto_aead_xchacha20poly1305_ietf_verify_detached(
        tag, c, clen, ad, adlen, NULL, n, k) != 0)
    return ERR_AUTH;
```

## Algorithm and curve policy
| Job | Approved | Never |
|---|---|---|
| Symmetric | AEAD only: AES-256-GCM, ChaCha20-Poly1305 | ECB, CBC without HMAC, DES |
| Key agreement | X25519 (`EVP_PKEY_X25519`) | RSA key transport where interop allows |
| Signatures | Ed25519 (`EVP_PKEY_ED25519`); ECDSA P-256 where interop forces it | DSA |
| Password hashing | Argon2id (`crypto_pwhash`) | MD5, SHA-1, bare SHA-256 |
| KDF from key material | HKDF (`EVP_KDF_HKDF`, `psa_hkdf_*`) | raw hash of a secret |
| Hash | SHA-256, SHA-3, SHAKE128/256 | MD5, SHA-1 outside legacy interop with a written waiver |

Prefer Ed25519/X25519 over NIST curves wherever interop allows; derive one key per purpose with HKDF instead of sharing a secret across protocols.

## Nonce and key handling
- Never reuse a (key, nonce) pair: GCM nonce reuse leaks plaintext XOR and the
  GHASH key. Use a 96-bit GCM nonce; prefer a persisted monotonic counter, and
  random nonces only below the birthday bound (32-bit random: ≤ 2^16 messages per
  key). The real fix for nonce exhaustion is key rotation — rotate before 2^32
  messages per key and design the hook in from the start.
- libsodium's `xchacha20poly1305` takes a 192-bit nonce and removes the birthday problem; prefer it when you pick the protocol.
- Keys never in source, argv, or environment; load from a `0600` file or the kernel keyring and `mlock` the buffer.
- Zeroise with a compiler barrier — `OPENSSL_cleanse`, `explicit_bzero`,
  `sodium_free` — a plain `memset` on a dead store is deleted by the optimiser.
- Every key carries an id and a rotation hook from day one; ciphertexts record the id they were sealed under.
- Offload when the key must never touch RAM: HSM, TPM, or secure element. Secure
  boot anchors → c-bootloaders-and-firmware-update; co-processor drivers → c-peripheral-drivers.

## Deprecation watch
- Build with `OPENSSL_API_COMPAT=0x30000000L` and `-DOPENSSL_NO_DEPRECATED` so
  deprecated calls fail at compile time, not at the next upgrade.
- A deprecated API is a scheduled outage: `RSA_*`, `EVP_CIPHER_CTX_init`, `EVP_MD_CTX_init` disappear in a major release; budget the migration now.
- mbedTLS: prefer PSA entry points; the classic APIs shrink as PSA matures.

## Rules
- Never implement or "optimise" a primitive; call the library.
- Never `memcmp` a MAC, tag, or password hash; constant-time compare, one branch.
- Never reuse a nonce under one key; never share one key across protocols.
- Never ignore a crypto call's return value; drain the OpenSSL error queue on failure.
- Never leave key material in a buffer past its use: cleanse, then unlock.
- Never re-enable a deprecated API to make a build pass; migrate the call.

## Done when
- The build compiles with `OPENSSL_API_COMPAT` at the target major, no deprecated symbols remain.
- Every secret buffer is cleansed on release; a core-dump and log scan finds no key bytes.
- A test proves nonce reuse is impossible or rejected (counter monotonicity or nonce-store check).
- Every MAC or tag comparison uses a constant-time function with exactly one branch.
- The library choice and algorithm set are in project docs, with a written waiver per exception.
