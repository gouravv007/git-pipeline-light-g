#!/usr/bin/env python3
"""Verify that the offline wheelhouse exactly matches requirements.lock."""

from __future__ import annotations

from email.parser import BytesParser
import hashlib
from pathlib import Path
import re
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
LOCK_PATTERN = re.compile(
    r"^(?P<name>[A-Za-z0-9_.-]+)==(?P<version>[^\s]+) "
    r"--hash=sha256:(?P<hash>[0-9a-f]{64})$"
)
SDK_DISTRIBUTION = "git-pipeline-vendor-sdk"
SDK_PACKAGE_FILES = {
    "git_pipeline_vendor_sdk/__init__.py",
    "git_pipeline_vendor_sdk/py.typed",
    "git_pipeline_vendor_sdk/vendor-collaboration-profile.schema.json",
}


def normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def locked_requirements() -> dict[str, tuple[str, str]]:
    result: dict[str, tuple[str, str]] = {}
    for line_number, raw_line in enumerate(
        (ROOT / "requirements.lock").read_text(encoding="utf-8").splitlines(), 1
    ):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = LOCK_PATTERN.fullmatch(line)
        if match is None:
            raise ValueError(f"malformed lock line {line_number}: {raw_line!r}")
        name = normalize(match.group("name"))
        if name in result:
            raise ValueError(f"duplicate locked requirement: {name}")
        result[name] = (match.group("version"), match.group("hash"))
    return result


def wheel_identity(path: Path) -> tuple[str, str, str]:
    with ZipFile(path) as archive:
        metadata_paths = [
            name for name in archive.namelist() if name.endswith(".dist-info/METADATA")
        ]
        if len(metadata_paths) != 1:
            raise ValueError(f"{path.name} has {len(metadata_paths)} METADATA files")
        metadata = BytesParser().parsebytes(archive.read(metadata_paths[0]))
    name = metadata.get("Name")
    version = metadata.get("Version")
    if not name or not version:
        raise ValueError(f"{path.name} lacks package name or version metadata")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return normalize(name), version, digest


def sdk_surface_violations(path: Path) -> list[str]:
    with ZipFile(path) as archive:
        package_files = {
            name for name in archive.namelist() if ".dist-info/" not in name
        }
    if package_files == SDK_PACKAGE_FILES:
        return []
    return [
        f"{path.name} public package allowlist mismatch: "
        f"{sorted(package_files ^ SDK_PACKAGE_FILES)}"
    ]


def violations() -> list[str]:
    problems: list[str] = []
    try:
        locked = locked_requirements()
    except ValueError as error:
        return [str(error)]

    observed: dict[str, tuple[str, str, str]] = {}
    for wheel in sorted(ROOT.glob("*.whl")):
        try:
            name, version, digest = wheel_identity(wheel)
        except ValueError as error:
            problems.append(str(error))
            continue
        if name in observed:
            problems.append(f"multiple wheels found for {name}")
        observed[name] = (version, digest, wheel.name)

    for missing in sorted(locked.keys() - observed.keys()):
        problems.append(f"locked wheel is missing: {missing}")
    for extra in sorted(observed.keys() - locked.keys()):
        problems.append(f"unlocked wheel is present: {observed[extra][2]}")
    for name in sorted(locked.keys() & observed.keys()):
        locked_version, locked_hash = locked[name]
        version, digest, filename = observed[name]
        if version != locked_version:
            problems.append(
                f"{filename} version {version} does not match {locked_version}"
            )
        if digest != locked_hash:
            problems.append(f"{filename} SHA-256 does not match requirements.lock")
        if name == SDK_DISTRIBUTION:
            wheel = ROOT / filename
            problems.extend(sdk_surface_violations(wheel))
    return problems


def main() -> int:
    problems = violations()
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1
    print("Offline wheel bundle exactly matches requirements.lock.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
