#!/usr/bin/env python3
"""Exercise fail-closed public bundle and contract boundaries."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ci"))
sys.path.insert(0, str(ROOT / "tools" / "git-pipeline"))

import validate_contracts  # noqa: E402
import verify_bundle  # noqa: E402


class PublicBoundaryAdversarialTests(unittest.TestCase):
    def _contract_paths(self, directory: Path) -> tuple[Path, Path, Path]:
        profile = directory / "profile.json"
        policy = directory / "policy.json"
        schema = directory / "schema.json"
        shutil.copy2(validate_contracts.PROFILE, profile)
        shutil.copy2(validate_contracts.AUTOMATION_POLICY, policy)
        shutil.copy2(validate_contracts.AUTOMATION_SCHEMA, schema)
        return profile, policy, schema

    def _run_contracts(self, profile: Path, policy: Path, schema: Path) -> int:
        with (
            patch.object(validate_contracts, "PROFILE", profile),
            patch.object(validate_contracts, "AUTOMATION_POLICY", policy),
            patch.object(validate_contracts, "AUTOMATION_SCHEMA", schema),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            return validate_contracts.main()

    def test_contract_mutations_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw_directory:
            profile, policy, schema = self._contract_paths(Path(raw_directory))
            self.assertEqual(self._run_contracts(profile, policy, schema), 0)

            policy_value = json.loads(policy.read_text(encoding="utf-8"))
            policy_value["repository_id"] = 9999
            policy.write_text(json.dumps(policy_value), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "different repository IDs"):
                self._run_contracts(profile, policy, schema)

            policy_value["repository_id"] = 1001
            policy_value["llm"]["receipt_required"] = False
            policy.write_text(json.dumps(policy_value), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "invalid vendor automation policy"):
                self._run_contracts(profile, policy, schema)

            profile_value = json.loads(profile.read_text(encoding="utf-8"))
            profile_value["workflow"]["require_exact_head_review"] = False
            profile.write_text(json.dumps(profile_value), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "invalid vendor profile"):
                self._run_contracts(profile, policy, schema)

    def test_private_module_injection_fails_even_with_matching_hash(self) -> None:
        source = next(
            (ROOT / "tools" / "git-pipeline").glob("git_pipeline_vendor_sdk-*.whl")
        )
        with tempfile.TemporaryDirectory() as raw_directory:
            directory = Path(raw_directory)
            wheel = directory / source.name
            shutil.copy2(source, wheel)
            with zipfile.ZipFile(wheel, "a") as archive:
                archive.writestr("git_pipeline/security_policy.py", "")
            digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
            (directory / "requirements.lock").write_text(
                f"git-pipeline-vendor-sdk==0.1.0.dev0 --hash=sha256:{digest}\n",
                encoding="utf-8",
            )
            with patch.object(verify_bundle, "ROOT", directory):
                problems = verify_bundle.violations()
            self.assertEqual(len(problems), 1)
            self.assertIn("public package allowlist mismatch", problems[0])


if __name__ == "__main__":
    unittest.main()
