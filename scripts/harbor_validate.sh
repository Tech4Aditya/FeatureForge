#!/bin/bash
# Real Harbor check (needs Docker). Oracle must score 1.0, nop must score 0.0 on every task.
set -e
pip install harbor==0.25.0
harbor run -p out/tasks -a oracle
harbor run -p out/tasks -a nop
