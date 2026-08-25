#!/usr/bin/env sh
set -eu
export PYTHONDONTWRITEBYTECODE=1

python_command=${PYTHON:-python3}
venv_path=${VENV_PATH:-.git-pipeline-venv}

"$python_command" tools/git-pipeline/verify_bundle.py
"$python_command" -m venv "$venv_path"
"$venv_path/bin/python" -m pip install \
  --disable-pip-version-check \
  --no-index \
  --only-binary=:all: \
  --find-links tools/git-pipeline \
  --require-hashes \
  -r tools/git-pipeline/requirements.lock
"$venv_path/bin/python" ci/validate_contracts.py
"$venv_path/bin/python" examples/vendor_sdk_quickstart.py >/dev/null
"$venv_path/bin/python" ci/adversarial_tests.py

printf '%s\n' "Portable git-pipeline-light gates passed."
