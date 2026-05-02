from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Paper:
    paper_id: str
    title: str
    authors: tuple[str, ...]
    abstract: str
    url: str
    pdf_url: str | None
    published: datetime
    updated: datetime
    categories: tuple[str, ...]
    source: str = "arXiv"


@dataclass(frozen=True)
class PaperSummary:
    paper: Paper
    short_summary: str
    new_thing: str
    problem_solved: str
    why_it_matters: str

