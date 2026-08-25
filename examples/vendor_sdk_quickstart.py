"""Build vendor GitHub requests without sending them."""

from __future__ import annotations

import json
from pathlib import Path

from git_pipeline_vendor_sdk import VendorGitHubClient

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Print three deterministic request plans; perform no network mutation."""

    profile = json.loads(
        (ROOT / ".git-pipeline/vendor-profile.json").read_text(encoding="utf-8")
    )
    client = VendorGitHubClient(profile)
    plans = (
        client.prepare_issue(
            "Example integration question",
            "This issue remains in the vendor-visible repository.",
            labels=("vendor-intake",),
        ),
        client.prepare_pull_request(
            "Example safe change",
            "vendor/example-safe-change",
            "Draft first; checks and exact-head review are still required.",
        ),
        client.prepare_exact_head_review(
            7,
            "a" * 40,
            "Fixture proof only: replace with evidence from the exact PR head.",
        ),
    )
    output = [
        {"method": plan.method, "path": plan.path, "body": dict(plan.body)}
        for plan in plans
    ]
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
