"""Refresh the GitHub metadata blocks in the profile README."""

import html
import json
import logging
import os
import re
from datetime import date, datetime
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen


OWNER = "rohannc"
README = Path(__file__).resolve().parents[1] / "README.md"
CODOLIO_STATS = "https://raw.githubusercontent.com/rohannc/My_Portfolio/HEAD/src/data/codolioStats.json"
FEATURED = (
    (
        "FinalYearProject_DeepFakeImageDetection",
        "Deepfake detection",
        "deepfake",
        "I built the image forensics workflow and integrated it with the frontend. "
        "Error Level Analysis lets users inspect compression differences alongside the model’s prediction.",
    ),
    (
        "Khoj-The_Ultimate_Guide",
        "Khoj",
        "khoj",
        "I built a Spring Boot API and Vue interface for patients, doctors and clinics "
        "to manage appointments, prescriptions and medical records.",
    ),
    (
        "Binary-Hackathon-2025",
        "The Eleven",
        "eleven",
        "For the Binary hackathon, our team used Gemma to estimate fantasy cricket "
        "player credits from recent match statistics and served them through Flask.",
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


def repo_url(repo):
    name = repo["name"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in {".", ".."}:
        raise ValueError(f"Invalid GitHub repository name: {name!r}")
    return f"https://github.com/{OWNER}/{name}"


def featured_projects(repositories):
    cards = []
    notes = []
    for name, title, artwork, description in FEATURED:
        repo = repositories[name]
        url = repo_url(repo)
        cards.append(
            f'  <a href="{url}"><picture>\n'
            f'    <source media="(prefers-reduced-motion: reduce)" srcset="./assets/{artwork}.png">\n'
            f'    <img src="./assets/{artwork}.svg" width="242" alt="{safe_text(title)} repository">\n'
            '  </picture></a>'
        )
        metadata = []
        if repo["language"]:
            metadata.append(f"Primary language on GitHub · <code>{safe_text(repo['language'])}</code>")
        stars = repo["stargazers_count"]
        if stars:
            metadata.append(f"{stars} {'star' if stars == 1 else 'stars'}")
        entry = f'<p><strong><a href="{url}">{safe_text(title)}</a></strong><br>{safe_text(description)}'
        if metadata:
            entry += "<br><sub>" + " · ".join(metadata) + "</sub>"
        notes.append(entry + "</p>")
    gallery = "\n  &nbsp;\n".join(cards)
    return (
        f'<p align="center">\n{gallery}\n</p>\n\n'
        '<div align="center">\n<details>\n<summary>Project notes and repository details</summary>\n\n'
        + "\n\n".join(notes) + "\n\n</details>\n</div>"
    )


def recent_work(repositories):
    excluded = {project[0] for project in FEATURED}
    excluded.add(OWNER)
    eligible = (
        repo for name, repo in repositories.items()
        if name not in excluded and not repo["fork"] and not repo["archived"] and repo["pushed_at"]
    )
    recent = sorted(eligible, key=lambda repo: (repo["pushed_at"], repo["name"]), reverse=True)[:3]
    rows = []
    for repo in recent:
        pushed = datetime.fromisoformat(repo["pushed_at"]).date().isoformat()
        language = f" · <code>{safe_text(repo['language'])}</code>" if repo["language"] else ""
        label = repo["name"].replace("_", " ").replace("-", " ")
        rows.append(f'  <a href="{repo_url(repo)}">{safe_text(label)}</a>{language} · {pushed}')
    if not rows:
        return "<p>No recent public repositories to show.</p>"
    return '<p align="center">\n' + "<br>\n".join(rows) + "\n</p>"


def coding_record():
    with urlopen(CODOLIO_STATS, timeout=15) as response:
        stats = json.load(response)
    published = date.fromisoformat(stats["publishedOn"])
    counts = [stats[key] for key in ("totalSolved", "contestsAttended", "maxStreak")]
    if any(type(count) is not int or count < 0 for count in counts):
        raise ValueError("Invalid coding statistics")
    solved, contests, streak = counts
    return (
        f'<p align="center"><strong>{solved:,}</strong> problems solved &nbsp; · &nbsp; '
        f'<strong>{contests:,}</strong> contests &nbsp; · &nbsp; '
        f'<strong>{streak:,}</strong> days in my longest streak<br>\n'
        f'  <sub>Codolio snapshot · {published:%d %b %Y}</sub>\n</p>'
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
    try:
        record = coding_record()
    except (OSError, HTTPException, ValueError, KeyError, TypeError) as error:
        logging.warning("Keeping previous Codolio snapshot: %s", error)
    else:
        updated = replace_block(updated, "coding", record)
    if updated != original:
        README.write_text(updated, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
