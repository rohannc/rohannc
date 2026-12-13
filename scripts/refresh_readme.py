"""Refresh the GitHub metadata blocks in the profile README."""

import html
import json
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen


OWNER = "rohannc"
README = Path(__file__).resolve().parents[1] / "README.md"
FEATURED = (
    (
        "FinalYearProject_DeepFakeImageDetection",
        "Deepfake Image Detection",
        "My final-year project, combining a web interface with Python-based image detection.",
    ),
    (
        "CardiovascularDiseaseAPI",
        "Cardiovascular Disease API",
        "A Flask API that serves predictions from a cardiovascular disease model.",
    ),
    (
        "Binary-Hackathon-2025",
        "The Eleven",
        "Our Binary Hackathon project uses cricket statistics and Gemma to calculate player credits for a fantasy cricket app, served through Flask.",
    ),
)


def fetch_repositories():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "rohannc-profile"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"

    repositories = []
    for page in range(1, 1000):
        url = f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}"
        with urlopen(Request(url, headers=headers), timeout=20) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Expected a repository list from GitHub")
        repositories.extend(batch)
        if len(batch) < 100:
            return repositories
    raise ValueError("Repository listing exceeded the pagination limit")


def safe_text(value):
    escaped = html.escape(" ".join(value.split()), quote=False)
    return re.sub(r"([\\`*_{}\[\]()~|@#!])", r"\\\1", escaped)


def repo_link(repo, label):
    name = repo["name"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in {".", ".."}:
        raise ValueError(f"Invalid GitHub repository name: {name!r}")
    return f"[{safe_text(label)}](https://github.com/{OWNER}/{name})"


def featured_projects(repositories):
    rows = []
    for name, title, description in FEATURED:
        repo = repositories[name]
        metadata = []
        if repo["language"]:
            metadata.append(f"Primary GitHub language · {safe_text(repo['language'])}")
        stars = repo["stargazers_count"]
        if stars:
            metadata.append(f"{stars} {'star' if stars == 1 else 'stars'}")
        entry = f"### {repo_link(repo, title)}\n\n{description}"
        if metadata:
            entry += "\n\n_" + " · ".join(metadata) + "_"
        rows.append(entry)
    return "\n\n".join(rows)


def recent_work(repositories):
    excluded = {OWNER, *(name for name, _, _ in FEATURED)}
    eligible = (
        repo for name, repo in repositories.items()
        if name not in excluded and not repo["fork"] and not repo["archived"] and repo["pushed_at"]
    )
    recent = sorted(eligible, key=lambda repo: (repo["pushed_at"], repo["name"]), reverse=True)[:3]
    rows = []
    for repo in recent:
        pushed = datetime.fromisoformat(repo["pushed_at"]).date().isoformat()
        details = [safe_text(repo["language"])] if repo["language"] else []
        details.append(f"pushed {pushed}")
        rows.append(f"- {repo_link(repo, repo['name'])} · {' · '.join(details)}")
    return "\n".join(rows) or "No recent public repositories to show."


def replace_block(readme, name, content):
    start = f"<!-- {name}:start -->\n"
    end = f"\n<!-- {name}:end -->"
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise ValueError(f"Expected exactly one marker pair for {name}")
    before, _, remainder = readme.partition(start)
    _, separator, after = remainder.partition(end)
    if not separator:
        raise ValueError(f"Markers are out of order for {name}")
    return f"{before}{start}\n{content}\n{end}{after}"


def main():
    original = README.read_text(encoding="utf-8")
    repositories = {repo["name"]: repo for repo in fetch_repositories() if not repo["private"]}
    updated = replace_block(original, "featured", featured_projects(repositories))
    updated = replace_block(updated, "recent-work", recent_work(repositories))
    if updated != original:
        README.write_text(updated, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
