#!/usr/bin/env python3
"""Get the newest data files from the `data` branch (the back end force-pushes them there every hour; site/ holds a daily snapshot).

    python3 scripts/fetch_data.py [DEST_DIR]   # default site/: the files are written over the committed copies in the working tree

As a module: `fetch()` returns {file name: text} for the files the branch has ({} when it can't be read). It uses git, so it works wherever the
repository was cloned (Actions, the artifact refresh tasks).
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ("data.json", "ask-data.json", "company-data.json", "battle-data.json", "transfer-data.json", "enemy-data.json")


def fetch(root=ROOT, branch="data"):
    git = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)
    r = git("fetch", "-q", "--depth=1", "origin", branch)
    if r.returncode:
        print(f"fetch_data: the {branch} branch could not be fetched ({r.stderr.strip()[:200]}); using the committed copies", file=sys.stderr)
        return {}
    out = {}
    for name in FILES:
        r = git("show", f"FETCH_HEAD:{name}")
        if r.returncode == 0:
            try:
                json.loads(r.stdout)
            except ValueError:
                print(f"fetch_data: {name} on the {branch} branch is not valid JSON; skipped", file=sys.stderr)
                continue
            out[name] = r.stdout
    return out


def write(files, dest):
    """Write the files over `dest` atomically (a file is never half written)."""
    for name, text in files.items():
        fd, tmp = tempfile.mkstemp(dir=dest, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, os.path.join(dest, name))


if __name__ == "__main__":
    dest = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "site")
    got = fetch()
    if "data.json" not in got:
        print("fetch_data: no data.json from the data branch; nothing written")
        sys.exit(0)   # the committed copies are still a usable fallback
    write(got, dest)
    print(f"fetch_data: wrote {', '.join(sorted(got))} (generated {json.loads(got['data.json'])['generated']})")
