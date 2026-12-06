#!/bin/bash
# Real Harbor check. Needs Docker (Docker Desktop with WSL integration on Windows) and python3-venv.
# Oracle must score 1.0, nop must score 0.0 on every task.
set -e
cd "$(dirname "$0")/.."
python3 -m venv .venv-harbor
source .venv-harbor/bin/activate
pip install -q harbor==0.25.0
harbor lint out/tasks/* || true
harbor run -p out/tasks -a oracle
harbor run -p out/tasks -a nop
