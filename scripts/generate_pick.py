#!/usr/bin/env python3
"""Turn an "Adding a Pick" issue form submission into a Hugo data file under data/picks/.

Reads ISSUE_BODY and ISSUE_NUMBER from the environment. The body is untrusted user input,
so it must only ever reach this script through env vars, never be interpolated into a shell command.
"""
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

SHOWS = {
    "LINUX Unplugged": "linux-unplugged",
    "This Week in Bitcoin": "this-week-in-bitcoin",
    "The Launch": "the-launch",
    "Jupiter Extras": "jupiter-extras",
    "Coder Radio": "coder-radio",
    "Linux Action News": "linux-action-news",
    "Office Hours": "office-hours",
    "Self-Hosted": "self-hosted",
}

# GitHub renders optional fields left empty as this literal
NO_RESPONSE = "_No response_"


def parse_form(body: str) -> dict:
    parts = re.split(r"^### (.+?)\s*$", body.replace("\r\n", "\n"), flags=re.M)
    fields = {}
    for label, value in zip(parts[1::2], parts[2::2]):
        value = value.strip()
        fields[label.strip()] = "" if value == NO_RESPONSE else value
    return fields


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9.]+", "-", title.lower())
    # the slug is also used in a git branch name, which can't contain ".." or end in ".lock"
    slug = re.sub(r"\.{2,}", ".", slug)
    slug = re.sub(r"\.lock$", "", slug).strip("-.")
    if not slug:
        raise ValueError(f"Pick name {title!r} has no usable characters for a file name")
    return slug


def build_pick(fields: dict) -> dict:
    title = " ".join(fields.get("Name", "").split())
    if not title:
        raise ValueError("Name is required")

    url = fields.get("Pick URL", "").strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc or any(c.isspace() for c in url):
        raise ValueError(f"Pick URL must be a single http(s) link, got {url!r}")

    description = " ".join(fields.get("Description", "").split())
    if not description:
        raise ValueError("Description is required")

    episode = fields.get("Episode Number", "").strip()
    if not re.fullmatch(r"\d+", episode) or int(episode) < 1:
        raise ValueError(f"Episode Number must be a positive whole number, got {episode!r}")

    show = fields.get("Show", "").strip()
    if not show:
        raise ValueError("Show is required")
    if show not in SHOWS:
        raise ValueError(f"Show must be exactly one of {', '.join(SHOWS)}, got {show!r}")

    return {
        "title": title,
        "url": url,
        "description": description,
        "license": " ".join(fields.get("License", "").split()) or None,
        "shows": [{"episode": int(episode), "show": show, "slug": SHOWS[show]}],
    }


def load_pick(path: Path) -> dict:
    # scraped files end with a bare "---", which PyYAML reads as a second, empty document
    return next(yaml.safe_load_all(path.read_text(encoding="utf-8")))


def normalize(title) -> str:
    return " ".join(str(title).split()).casefold()


def find_existing(title: str, picks_dir: Path) -> Path | None:
    # match on the title, not the file name: some scraped files have names that don't match slugify(title)
    wanted = normalize(title)
    for path in sorted(picks_dir.glob("*.yaml")):
        if normalize(load_pick(path).get("title", "")) == wanted:
            return path
    return None


def dump_pick(pick: dict, path: Path) -> None:
    text = yaml.safe_dump(pick, sort_keys=True, allow_unicode=True)
    path.write_text(f"---\n{text}---", encoding="utf-8")


def write_pick(pick: dict, picks_dir: Path) -> tuple[Path, bool]:
    """Returns the pick's file and whether it changed. An unchanged file means the episode was already listed."""
    path = find_existing(pick["title"], picks_dir)
    if path is None:
        path = picks_dir / f"{slugify(pick['title'])}.yaml"
        if path.exists():
            raise ValueError(f"{path.name} already holds a different pick, {load_pick(path).get('title')!r}")
        dump_pick(pick, path)
        return path, True
    existing = load_pick(path)
    seen = {(str(s["slug"]), str(s["episode"])) for s in existing["shows"]}
    new = [s for s in pick["shows"] if (s["slug"], str(s["episode"])) not in seen]
    if not new:
        return path, False
    existing["shows"].extend(new)
    dump_pick(existing, path)
    return path, True


def generate(body: str, issue_number: int, picks_dir: Path) -> dict:
    pick = build_pick(parse_form(body))
    path, changed = write_pick(pick, picks_dir)
    return {
        "file": str(path),
        "title": pick["title"],
        "branch": f"{issue_number}-{path.stem}",
        "status": "added" if changed else "duplicate",
    }


def main() -> int:
    try:
        number = int(os.environ["ISSUE_NUMBER"])
        result = generate(os.environ["ISSUE_BODY"], number, Path(os.environ.get("PICKS_DIR", "data/picks")))
    except (ValueError, yaml.YAMLError) as e:
        print(f"::error::{e}")
        return 1
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        for key, value in result.items():
            out.write(f"{key}={value}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
