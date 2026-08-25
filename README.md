# git-pipeline-light

> **Review hold:** the private monolithic `git_pipeline` wheel has been removed.
> The replacement `git-pipeline-vendor-sdk` bundle passed local package-surface
> and adversarial gates, but must not merge or ship until an identity-distinct
> reviewer approves the exact pushed head. See
> [ADVERSARIAL_REVIEW.md](ADVERSARIAL_REVIEW.md).

This private repository is the thin vendor-facing integration for Git Pipeline.
Replace only the public profile placeholders with owner-issued values. The
example is a no-network dry run; every CI entry point installs the same
owner-provided, hash-locked public SDK and JSON Schema dependencies before
validating the profile and repository policy.

Normal work starts with the issue form or a draft pull request. An author agent
may prepare a change, but a distinct reviewer must review the exact current head
SHA and attach evidence. A merger must re-fetch the head immediately before
merging. The private intake worker observes the public event separately;
vendors never receive a private route map, internal token, or internal URL.

The package remains proprietary until the owner supplies vendor distribution
terms. Technical audit success is not permission to redistribute it.

The bundle is locked for the GitHub-hosted Ubuntu x86_64 / Python 3.11 runner
used by this repository. It contains no private Git Pipeline package and no
cryptography/CFFI stack. See [SOURCE_PROVENANCE.md](SOURCE_PROVENANCE.md) for
the exact source, artifact digest, and admission evidence. Jenkins or Tekton may
invoke the repository-owned commands, but executor configuration and promotion
policy do not belong here. GitHub Actions and the thin `Jenkinsfile` both call
`ci/verify-light.sh`; a Tekton Task should call that same command.
