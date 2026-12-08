"""Resolve deduplicated register GitHub evidence against pinned Git trees."""
import argparse
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urlsplit

from acquisition_qa import JST, ROOT, digest, screen_register, write_json


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=50)


def resolve_links(report):
    repo = "/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/"
    names = {ref.removeprefix("refs/heads/"): oid for oid, ref in
             (row.split() for row in git("ls-remote", "--heads", "origin").decode().splitlines())}
    links = {}
    for record in report["records"]:
        for url in re.findall(r"https://github\.com/[^；\s]+", record["evidence_links"]):
            links.setdefault(url, []).append(record["id"])
    known_refs = sorted(names, key=len, reverse=True)

    def locate(url):
        result = {"url": url, "items": sorted(set(links[url]))}
        path = unquote(urlsplit(url).path)
        if not path.startswith(repo):
            return {**result, "status": "OTHER_REPOSITORY"}
        mode, _, target = path.removeprefix(repo).partition("/")
        ref = next((r for r in known_refs if target.startswith(r + "/")), target.partition("/")[0])
        revision = names.get(ref, ref if re.fullmatch("[a-f0-9]{40}", ref) else "")
        relative = target.removeprefix(ref + "/")
        if mode not in {"blob", "tree"} or not revision or relative == target:
            return {**result, "status": "UNRESOLVED_REFERENCE"}
        try:
            entry = git("ls-tree", "-z", revision, "--", relative).decode().strip("\0")
        except subprocess.SubprocessError:
            return {**result, "status": "REF_UNAVAILABLE", "commit": revision, "path": relative}
        if not entry:
            return {**result, "status": "MISSING_AT_REF", "commit": revision, "path": relative}
        description, file_path = entry.split("\t", 1)
        _, kind, oid = description.split()
        return {**result, "status": "PATH_VERIFIED", "commit": revision, "path": file_path,
                "object_type": kind, "git_oid": oid}

    resolved = [locate(url) for url in sorted(links)]
    # Reuse local blobs. Fetch/cache only explicitly selected high-priority content.
    targets = {}
    for entry in resolved:
        if entry.get("object_type") == "blob":
            targets.setdefault(entry["git_oid"], []).append(entry)
    bulk = subprocess.run(["git", "cat-file", "--batch-check"], cwd=ROOT,
                          input=("".join(f"{oid}\n" for oid in targets)).encode(), capture_output=True,
                          check=True, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"}, timeout=30)
    local = {}
    for row in bulk.stdout.decode().splitlines():
        parts = row.split()
        if len(parts) == 3:
            local[parts[0]] = int(parts[2])

    def read(oid):
        group = targets[oid]
        if oid not in local:
            return
        if local[oid] > 20_000_000:
            return
        try:
            raw = git("cat-file", "blob", oid)
        except subprocess.SubprocessError:
            return
        for entry in group:
            entry.update(status="CONTENT_HASHED", sha256=digest(raw), bytes=len(raw))

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(read, targets))
    return {"checked_at_jst": datetime.now(JST).isoformat(), "links": resolved}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    write_json(args.report, resolve_links(screen_register()))
