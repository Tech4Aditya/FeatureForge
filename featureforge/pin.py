import subprocess
from pathlib import Path

REPO_URL = "https://github.com/pallets/click.git"
BASELINE_SHA = "08b803cf32ceb2ae6a772c62d5da42757a897d44"


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def pin(work: Path, url=REPO_URL, sha=BASELINE_SHA) -> Path:
    """Clone `url` into work/repo and hard-checkout the verified baseline commit."""
    repo = work / "repo"
    if not repo.exists():
        sh("git", "clone", "-q", url, str(repo))
    sh("git", "checkout", "-q", "--force", sha, cwd=repo)
    sh("git", "clean", "-fdq", cwd=repo)
    head = sh("git", "rev-parse", "HEAD", cwd=repo)
    assert head == sha, f"baseline mismatch: {head} != {sha}"
    return repo.resolve()
