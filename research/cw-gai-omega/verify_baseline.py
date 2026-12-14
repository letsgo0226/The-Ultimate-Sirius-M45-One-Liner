"""Re hash pinned public Git objects; no network."""
import hashlib
import json
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(["git", "-C", str(P), *args], timeout=30)


baselines = json.loads((P/"baseline-sha256.json").read_bytes())
count = 0
for rev, paths in baselines.items():
    scope = "research/gai-omega" if "research/gai-omega/README.md" in paths else "research/npp-omega"
    names = git("ls-tree", "-r", "--name-only", "--full-tree", rev, "--", scope, ".github/workflows").decode().splitlines()
    if not names or set(names) != set(paths):
        raise AssertionError("inventory change")
    for path, digest in paths.items():
        if hashlib.sha256(git("show", f"{rev}:{path}")).hexdigest() != digest:
            raise AssertionError(path)
        count += 1
print(f"PASS: {count} pinned baseline blobs rehashed")
