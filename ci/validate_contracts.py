#!/usr/bin/env python3
"""Validate public collaboration inputs without importing private code."""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import cast

from git_pipeline_vendor_sdk import VendorSDKError, validate_vendor_profile
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / ".git-pipeline" / "vendor-profile.json"
AUTOMATION_POLICY = ROOT / ".git-pipeline" / "vendor-automation-policy.json"
AUTOMATION_SCHEMA = ROOT / "contracts" / "vendor-automation-policy.schema.json"


def _object(path: Path) -> Mapping[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return cast(Mapping[str, object], value)


def main() -> int:
    profile = _object(PROFILE)
    try:
        validate_vendor_profile(profile)
    except VendorSDKError as exc:
        raise SystemExit(f"invalid vendor profile: {exc}") from exc

    policy = _object(AUTOMATION_POLICY)
    schema = _object(AUTOMATION_SCHEMA)
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema).iter_errors(policy),
        key=lambda error: tuple(str(part) for part in error.absolute_path),
    )
    if errors:
        detail = "; ".join(error.message for error in errors)
        raise SystemExit(f"invalid vendor automation policy: {detail}")

    source = cast(Mapping[str, object], profile["source_repository"])
    if policy["repository_id"] != source["repository_id"]:
        raise SystemExit("vendor contracts bind different repository IDs")

    print("Public collaboration contracts are valid and source-bound.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
