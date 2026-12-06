#!/bin/bash
# Verifier: restores the hidden tests, runs them with the pristine pytest config, grades.
mkdir -p /logs/verifier
cd /app || exit 1
rm -rf tests && cp -r /tests/repo_tests tests
export PYTHONPATH="/tests:${PYTHONPATH:-}" FF_OUT=/logs/verifier/outcomes.json
python -m pytest -q -c /tests/pyproject.toml --rootdir /app -p ffplugin -p no:cacheprovider \
    --tb=short tests > /logs/verifier/pytest.log 2>&1
python /tests/grade.py /logs/verifier/outcomes.json /tests/f2p.json /tests/p2p.json /logs/verifier
