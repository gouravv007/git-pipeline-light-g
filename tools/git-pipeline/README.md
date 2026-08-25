# Audited local bundle

Place the owner-provided `requirements.lock` and its referenced wheels in this
directory. The lock must contain hashes for every wheel and must install with
`--no-index --only-binary=:all: --require-hashes`; the workflow resolves wheels
only from this directory. Do not point it at an internal Git repository,
mutable branch, or long-lived credential.

Run `python verify_bundle.py` after any bundle update. It rejects missing,
extra, version-mismatched, or hash-mismatched wheels before installation. It
also enforces the exact public SDK package-file allowlist, so a matching or
maliciously updated wheel hash cannot admit private implementation files.

The package owner must audit the archive with the private deny-term list before
handoff. The vendor repository contains only the audited public bundle.
