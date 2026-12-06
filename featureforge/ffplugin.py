"""Tiny pytest plugin: dump {nodeid: outcome} as JSON. Shipped into every task's tests/ dir."""
import json, os

_res = {}


def pytest_runtest_logreport(report):
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        _res[report.nodeid] = report.outcome


def pytest_sessionfinish(session):
    out = os.environ.get("FF_OUT")
    if out:
        with open(out, "w") as f:
            json.dump(_res, f)
