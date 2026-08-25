# Repository operating rules

This repository is a thin vendor-facing integration surface.

- Do not add private repository routes, internal service URLs, long-lived
  credentials, or internal security heuristics.
- Keep workflow steps executor-neutral and repository-owned. Jenkins, Tekton,
  and GitHub Actions are adapters, not policy authorities.
- Do not reimplement holds, approvals, exact-head validation, or promotion
  decisions here; call the versioned public SDK or validate against a pinned
  public contract schema.
- Keep installation offline, wheel-only, and hash-locked.
- Audit every proprietary wheel before admission and record exact provenance.
- Require pull requests and review of the exact current head for remote changes.
