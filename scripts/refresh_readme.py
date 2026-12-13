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
LEAD_PROJECT = "FinalYearProject_DeepFakeImageDetection"
FEATURED = (
    (
        LEAD_PROJECT,
        "Deepfake Image Detection",
        "A Python and Flask application that pairs a deep-learning classifier with Error Level Analysis to inspect potentially manipulated images.",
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
    return html.escape(" ".join(value.split()))


def repo_link(repo, label):
    name = repo["name"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in {".", ".."}:
        raise ValueError(f"Invalid GitHub repository name: {name!r}")
    return f'<a href="https://github.com/{OWNER}/{name}">{safe_text(label)}</a>'


def featured_projects(repositories):
    rows = []
    for name, title, description in FEATURED:
        repo = repositories[name]
        metadata = []
        if repo["language"]:
            metadata.append(f"GitHub primary language · <code>{safe_text(repo['language'])}</code>")
        stars = repo["stargazers_count"]
        if stars:
            metadata.append(f"{stars} {'star' if stars == 1 else 'stars'}")
        entry = f"<h3>{repo_link(repo, title)}</h3>\n<p>{safe_text(description)}</p>"
        if name == LEAD_PROJECT:
            entry += (
                '\n<p align="center"><picture>'
                '<source media="(prefers-color-scheme: light)" srcset="./assets/deepfake-pipeline-light.svg">'
                '<img src="./assets/deepfake-pipeline.svg" width="780" '
                'alt="Detection pipeline: image input, parallel model and forensic analysis, then a result.">'
                '</picture></p>'
                f'\n<p><strong>{repo_link(repo, "Explore the repository →")}</strong></p>'
                '\n<p><code>Python</code> <code>Flask</code> <code>OpenCV</code></p>'
            )
        if metadata:
            entry += "\n<p><sub>" + " · ".join(metadata) + "</sub></p>"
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
        language = f"<br><code>{safe_text(repo['language'])}</code>" if repo["language"] else ""
        rows.append(f'<tr><td>{repo_link(repo, repo["name"])}{language}</td><td>{pushed}</td></tr>')
    if not rows:
        return "<p>No recent public repositories to show.</p>"
    return (
        '<table>\n<thead><tr><th scope="col">Repository</th><th scope="col">Last push (UTC)</th></tr></thead>\n'
        "<tbody>\n" + "\n".join(rows) + "\n</tbody>\n</table>"
    )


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
