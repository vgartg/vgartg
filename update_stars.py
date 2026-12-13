#!/usr/bin/env python3
"""Refresh the star counts in the README repository table.

Reads the markdown table in README.md, looks up the current star count for
each known repo via the GitHub API and rewrites the last column. Rows whose
repo is unknown or whose lookup fails keep their existing value, so a transient
API error never zeroes the table. If nothing changed, README.md stays
byte-identical and the workflow makes no commit.
"""
import json
import os
import sys
import urllib.error
import urllib.request

REPOS = [
    "vgartg/jammer",
    "vgartg/ACI-Bot",
    "vgartg/Random-Data-Generator",
    "vgartg/Tic-Tac-Toe",
    "vgartg/Go-Auction",
    "vgartg/Elevator-Simulator",
    "vgartg/TG-Bot-with-DeepSeek-API-Integration",
    "vgartg/BlockCraft-Learner-Game",
    "vgartg/Web-Parsing-Bot",
    "vgartg/chasoslov-app",
    "Den0110/splyshechka",
    "vgartg/Claude-Communication-Bot",
    "vgartg/camparking",
    "vgartg/YART-Tent",
    "vgartg/Panther-and-Buninsky",
]

FILENAME = "README.md"


def get_stars(repo):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "vgartg-readme-stars",
        },
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.load(resp)
            return str(data["stargazers_count"])
    except (urllib.error.URLError, KeyError, ValueError) as e:
        print(f"skip {repo}: {e}", file=sys.stderr)
        return None


def match_repo(line):
    for repo in REPOS:
        if f"github.com/{repo}" in line or f"github.com/{repo})" in line:
            return repo
    return None


def main():
    try:
        with open(FILENAME, encoding="utf-8") as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"{FILENAME} not found", file=sys.stderr)
        return 1

    out = []
    changed = 0
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("|") and "github.com/" in stripped:
            parts = [p.strip() for p in line.split("|") if p.strip() != ""]
            repo = match_repo(line)
            if repo and len(parts) >= 4:
                stars = get_stars(repo)
                if stars is not None and stars != parts[3]:
                    print(f"{repo}: {parts[3]} -> {stars}")
                    parts[3] = stars
                    changed += 1
                line = f"| {parts[0]} | {parts[1]} | {parts[2]} | {parts[3]} |\n"
        out.append(line)

    if changed:
        with open(FILENAME, "w", encoding="utf-8") as f:
            f.writelines(out)
        print(f"updated {changed} row(s)")
    else:
        print("no changes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
