"""Check whether the CENSUS_API_KEY value from .env shows up anywhere it
shouldn't: tracked files, untracked (non-ignored) files, or Git history.

The key is loaded into memory to compare against file bytes, but it is
never passed to a subprocess as an argument, never written to a file, and
never printed. Only filenames/paths and match/no-match results are shown.
"""

import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values

REPO_ROOT = Path(
    subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
)
ENV_PATH = REPO_ROOT / ".env"


def load_key():
    values = dotenv_values(ENV_PATH)
    key = values.get("CENSUS_API_KEY")
    return key.encode("utf-8") if key else None


def git_bytes(args):
    return subprocess.run(
        ["git", *args], cwd=REPO_ROOT, capture_output=True, check=True
    ).stdout


def list_null_separated(args):
    raw = git_bytes(args).decode("utf-8", "surrogateescape")
    return [p for p in raw.split("\0") if p]


def search_worktree_files(rel_paths, needle, skip=frozenset()):
    hits = []
    for rel_path in rel_paths:
        if rel_path in skip:
            continue
        try:
            content = (REPO_ROOT / rel_path).read_bytes()
        except (FileNotFoundError, IsADirectoryError, PermissionError):
            continue
        if needle in content:
            hits.append(rel_path)
    return hits


def search_history(needle):
    """Scan every blob reachable from any ref, across all commits."""
    objects_raw = git_bytes(["rev-list", "--all", "--objects"]).decode(
        "utf-8", "surrogateescape"
    )
    path_by_hash = {}
    hashes = []
    for line in objects_raw.splitlines():
        if not line:
            continue
        obj_hash, _, path = line.partition(" ")
        hashes.append(obj_hash)
        path_by_hash[obj_hash] = path or obj_hash

    if not hashes:
        return []

    check = subprocess.run(
        ["git", "cat-file", "--batch-check=%(objectname) %(objecttype)"],
        cwd=REPO_ROOT,
        input="\n".join(hashes).encode(),
        capture_output=True,
        check=True,
    ).stdout.decode()

    blob_hashes = [
        line.split(" ")[0] for line in check.splitlines() if line.endswith(" blob")
    ]
    if not blob_hashes:
        return []

    data = subprocess.run(
        ["git", "cat-file", "--batch"],
        cwd=REPO_ROOT,
        input=("\n".join(blob_hashes) + "\n").encode(),
        capture_output=True,
        check=True,
    ).stdout

    hits = set()
    pos = 0
    while pos < len(data):
        header_end = data.index(b"\n", pos)
        obj_hash, obj_type, size_str = data[pos:header_end].decode().split(" ")
        size = int(size_str)
        content_start = header_end + 1
        content = data[content_start:content_start + size]
        if needle in content:
            hits.add(path_by_hash.get(obj_hash, obj_hash))
        pos = content_start + size + 1  # skip the trailing newline after content

    return sorted(hits)


def main():
    key = load_key()
    if key is None:
        print("CENSUS_API_KEY not found in .env; nothing to check.")
        return

    tracked = list_null_separated(["ls-files", "-z"])
    tracked_hits = search_worktree_files(tracked, key)

    untracked = list_null_separated(["ls-files", "--others", "--exclude-standard", "-z"])
    untracked_hits = search_worktree_files(untracked, key, skip={".env"})

    history_hits = search_history(key)

    print("Key check for CENSUS_API_KEY (value never printed):")
    print(f"- Tracked files ({len(tracked)} scanned): "
          + ("no match" if not tracked_hits else "FOUND in " + ", ".join(tracked_hits)))
    print(f"- Untracked, non-ignored files excluding .env ({len(untracked)} scanned): "
          + ("no match" if not untracked_hits else "FOUND in " + ", ".join(untracked_hits)))
    print(f"- Git history, all commits/blobs ({len(history_hits)} match{'es' if len(history_hits) != 1 else ''}): "
          + ("no match" if not history_hits else "FOUND in " + ", ".join(history_hits)))

    if tracked_hits or untracked_hits or history_hits:
        sys.exit(1)


if __name__ == "__main__":
    main()
