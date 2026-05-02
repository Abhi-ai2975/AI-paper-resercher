from __future__ import annotations

from pathlib import Path
import json

from .models import Paper


DEFAULT_SEEN_DB = Path(".paper-researcher-seen.json")


def load_seen(path: Path = DEFAULT_SEEN_DB) -> set[str]:
    if not path.exists():
        return set()

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return set()

    if not isinstance(data, list):
        return set()
    return {item for item in data if isinstance(item, str)}


def save_seen(papers: list[Paper], path: Path = DEFAULT_SEEN_DB) -> None:
    seen = load_seen(path)
    seen.update(paper.paper_id for paper in papers)
    path.write_text(json.dumps(sorted(seen), indent=2), encoding="utf-8")

