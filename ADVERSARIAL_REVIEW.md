# Adversarial review

## Current scope and status

- SDK source commit: `83044f8cae9a1ede73cf586b4b3935273cdcbe74`
- Artifact:
  `tools/git-pipeline/git_pipeline_vendor_sdk-0.1.0.dev0-py3-none-any.whl`
- SHA-256:
  `0b0b38cde6bde46b79106b60b7ec6fccb5be740af561a86081819befad25b829`
- Local mechanical review: passed
- Merge/distribution status: **HOLD** pending identity-distinct review of the
  exact pushed `git-pipeline-light` head

## Closed findings

The rejected monolithic wheel had 166 archive entries and 30 paths matching
sensitive surface terms such as `private`, `internal`, `credential`,
`promotion`, or `publish`. It exposed private routing, publishing, promotion,
ledger, provider, and internal-handoff implementation. That wheel, `cffi`,
`cryptography`, and `pycparser` have been removed from this repository.

The replacement wheel has six archive entries: three explicitly allowlisted
public SDK files and three standard distribution-metadata files. It declares no
runtime dependencies and does not provide the private `git_pipeline` package.

Adversarial automation now proves that:

- a profile whose repository identity differs from the policy is rejected;
- disabling required receipt enforcement is rejected;
- weakening exact-head review enforcement is rejected; and
- adding a private-looking module to the SDK wheel is rejected by the package
  allowlist even when an attacker also updates the lockfile to the forged hash.

The review also found a real cross-document mismatch: the profile named
repository `1001` while the policy named `100000001`. The policy now uses
`1001`, and `ci/validate_contracts.py` makes future drift a blocking failure.

## Remaining gate

Run `ci/verify-light.sh` against the exact committed head, push that head, and
attach the output and artifact digest to the pull request. A reviewer who is
identity-distinct from the author must independently verify that exact SHA.
Only that reviewer may clear the hold; authors and mechanical agents cannot
self-approve or merge around it.
