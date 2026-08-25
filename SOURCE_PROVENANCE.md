# Source provenance

## Current public SDK admission

- Source repository: `git_pipeline`
- Source commit: `83044f8cae9a1ede73cf586b4b3935273cdcbe74`
- Source pull request: `agentintern3-prog/git_pipeline#58`
- Package: `git-pipeline-vendor-sdk==0.1.0.dev0`
- Wheel: `git_pipeline_vendor_sdk-0.1.0.dev0-py3-none-any.whl`
- Wheel SHA-256:
  `0b0b38cde6bde46b79106b60b7ec6fccb5be740af561a86081819befad25b829`
- Runtime dependencies declared by the wheel: none
- Public package allowlist: `git_pipeline_vendor_sdk/__init__.py`,
  `git_pipeline_vendor_sdk/vendor-collaboration-profile.schema.json`, and
  `git_pipeline_vendor_sdk/py.typed`
- Review status: **HOLD** pending identity-distinct review of the exact pushed
  `git-pipeline-light` head

Admission evidence:

1. The standalone source package passed 26 tests with 100% statement and branch
   coverage; its exact source commit also passed root tests, type checks, lint,
   build inspection, mutation checks, and an isolated install.
2. The exact wheel contains six archive entries, only the three allowlisted
   package files plus standard distribution metadata, and cannot import the
   private `git_pipeline` package.
3. `tools/git-pipeline/verify_bundle.py` checks the lockfile inventory, versions,
   hashes, and the SDK's exact package-file allowlist before installation.
4. CI installs all requirements from local wheels with `--no-index`,
   `--only-binary=:all:`, and `--require-hashes`.
5. `ci/validate_contracts.py` validates the vendor profile through the public
   SDK, validates the repository policy against its public schema, and binds
   both documents to the same `repository_id`.

This record proves technical provenance, not legal redistribution authority.

## Superseded monolithic admission

The initial bundle used `git-pipeline==0.1.0.dev0` from source commit
`f6ecf144ab508bdf37ad3600274e8a43e3bdb160`, with wheel SHA-256
`b167c96c94ccac6eddf6d4b316233ea95fcd94e464ed72b60cfc36f4279e4ec6`.
Adversarial review found private and internal implementation modules in that
artifact. The wheel and its cryptography/CFFI-only dependency stack were
removed; they are not admitted inputs to the current bundle.
