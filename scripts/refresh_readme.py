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

from profile_cards import push_card, stats_card


OWNER = "rohannc"
README = Path(__file__).resolve().parents[1] / "README.md"
GENERATED = README.parent / "assets" / "generated"
CODOLIO_STATS = "https://raw.githubusercontent.com/rohannc/My_Portfolio/HEAD/src/data/codolioStats.json"
# Keep projects already described in the README out of the recent pushes list.
FEATURED_REPOS = {
    "FinalYearProject_DeepFakeImageDetection",
    "Khoj-The_Ultimate_Guide",
    "Binary-Hackathon-2025",
}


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


def picture(files, key, render, title, *data):
    files[f"{key}.svg"] = render(title, *data, mobile=False)
    files[f"{key}-mobile.svg"] = render(title, *data, mobile=True)
    return (
        '<picture>\n'
        f'    <source media="(max-width: 910px)" srcset="./assets/generated/{key}-mobile.svg">\n'
        f'    <img src="./assets/generated/{key}.svg" alt="{html.escape(title)}">\n'
        '  </picture>'
    )


def repo_url(repo):
    name = repo["name"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in {".", ".."}:
        raise ValueError(f"Invalid GitHub repository name: {name!r}")
    return f"https://github.com/{OWNER}/{name}"


def recent_work(repositories, files):
    excluded = FEATURED_REPOS | {OWNER}
    eligible = (
        repo for name, repo in repositories.items()
        if name not in excluded and not repo["fork"] and not repo["archived"] and repo["pushed_at"]
    )
    recent = sorted(eligible, key=lambda repo: (repo["pushed_at"], repo["name"]), reverse=True)[:3]
    rows = []
    for index, repo in enumerate(recent, start=1):
        url = repo_url(repo)
        pushed = datetime.fromisoformat(repo["pushed_at"]).strftime("%d %b %Y")
        label = re.sub(r"[_-]+", " ", repo["name"]).strip() or repo["name"]
        language = repo["language"]
        title = " · ".join(filter(None, (label, language, f"Pushed {pushed}")))
        image = picture(files, f"push-{index}", push_card, title, label, language, pushed)
        rows.append(f'<p align="center">\n  <a href="{url}">{image}</a>\n</p>')
    if not rows:
        return '<p align="center">No recent public repositories to show.</p>'
    return "\n\n".join(rows)


def coding_record(files):
    with urlopen(CODOLIO_STATS, timeout=15) as response:
        stats = json.load(response)
    published = date.fromisoformat(stats["publishedOn"]).strftime("%d %b %Y")
    counts = [stats[key] for key in ("totalSolved", "contestsAttended", "maxStreak")]
    if any(type(count) is not int or count < 0 for count in counts):
        raise ValueError("Invalid coding statistics")
    solved, contests, streak = counts
    title = (
        f"{solved:,} problems solved · {contests:,} contests · Longest streak of {streak:,} days. "
        f"Codolio snapshot · {published}"
    )
    image = picture(files, "coding", stats_card, title, counts, published)
    return f'<p align="center">\n  {image}\n</p>'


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
    files = {}
    repositories = {repo["name"]: repo for repo in fetch_repositories() if not repo["private"]}
    updated = replace_block(original, "recent-work", recent_work(repositories, files))
    try:
        record = coding_record(files)
    except (OSError, HTTPException, ValueError, KeyError, TypeError) as error:
        logging.warning("Keeping previous Codolio snapshot: %s", error)
    else:
        updated = replace_block(updated, "coding", record)
    GENERATED.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        path = GENERATED / name
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            path.write_text(content, encoding="utf-8", newline="\n")
    for path in GENERATED.glob("push-*.svg"):
        if re.fullmatch(r"push-\d+(-mobile)?\.svg", path.name) and path.name not in files:
            path.unlink()
    if updated != original:
        README.write_text(updated, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
