from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .models import Paper, PaperSummary


OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"
DEFAULT_MODEL = "gpt-4.1-mini"


def summarize_papers(papers: list[Paper], *, model: str | None = None) -> list[PaperSummary]:
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        return [_summarize_with_openai(paper, api_key=api_key, model=model) for paper in papers]
    return [_summarize_locally(paper) for paper in papers]


def _summarize_with_openai(paper: Paper, *, api_key: str, model: str | None) -> PaperSummary:
    payload = {
        "model": model or os.environ.get("AI_RESEARCHER_MODEL", DEFAULT_MODEL),
        "input": [
            {
                "role": "system",
                "content": (
                    "You summarize research papers for a technical reader. "
                    "Return compact JSON with keys short_summary, new_thing, "
                    "problem_solved, and why_it_matters. Be specific and do not hype."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "title": paper.title,
                        "authors": paper.authors,
                        "abstract": paper.abstract,
                        "categories": paper.categories,
                        "published": paper.published.isoformat(),
                        "updated": paper.updated.isoformat(),
                    }
                ),
            },
        ],
        "text": {
            "format": {
                "type": "json_schema",
                "name": "paper_summary",
                "schema": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "short_summary": {"type": "string"},
                        "new_thing": {"type": "string"},
                        "problem_solved": {"type": "string"},
                        "why_it_matters": {"type": "string"},
                    },
                    "required": ["short_summary", "new_thing", "problem_solved", "why_it_matters"],
                },
                "strict": True,
            }
        },
    }
    request = Request(
        OPENAI_RESPONSES_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ai-paper-researcher/0.1",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, OSError, json.JSONDecodeError) as exc:
        fallback = _summarize_locally(paper)
        return PaperSummary(
            paper=paper,
            short_summary=fallback.short_summary,
            new_thing=f"OpenAI summary failed; local estimate: {fallback.new_thing}",
            problem_solved=fallback.problem_solved,
            why_it_matters=fallback.why_it_matters,
        )

    try:
        content = _extract_response_text(data)
        parsed = json.loads(content)
    except (ValueError, json.JSONDecodeError):
        local = _summarize_locally(paper)
        parsed = {
            "short_summary": local.short_summary,
            "new_thing": local.new_thing,
            "problem_solved": local.problem_solved,
            "why_it_matters": local.why_it_matters,
        }

    return PaperSummary(
        paper=paper,
        short_summary=str(parsed.get("short_summary", "")).strip(),
        new_thing=str(parsed.get("new_thing", "")).strip(),
        problem_solved=str(parsed.get("problem_solved", "")).strip(),
        why_it_matters=str(parsed.get("why_it_matters", "")).strip(),
    )


def _extract_response_text(data: dict) -> str:
    if isinstance(data.get("output_text"), str):
        return data["output_text"]

    for item in data.get("output", []):
        for content in item.get("content", []):
            if content.get("type") == "output_text" and isinstance(content.get("text"), str):
                return content["text"]
    raise ValueError("OpenAI response did not contain output text")


def _summarize_locally(paper: Paper) -> PaperSummary:
    sentences = _split_sentences(paper.abstract)
    short_summary = " ".join(sentences[:2]) or paper.abstract[:300]
    new_thing = _first_sentence_matching(
        sentences,
        ("we propose", "we introduce", "novel", "new", "first", "present"),
        default="The paper appears to introduce or evaluate a method described in the abstract.",
    )
    problem_solved = _first_sentence_matching(
        sentences,
        ("problem", "challenge", "limitation", "difficult", "cost", "accuracy", "efficient"),
        default="The target problem is not explicit in the abstract; inspect the PDF for details.",
    )
    why_it_matters = _first_sentence_matching(
        sentences,
        ("improve", "outperform", "effective", "efficient", "state-of-the-art", "robust"),
        default="It may matter if the claimed contribution holds across realistic benchmarks.",
    )
    return PaperSummary(
        paper=paper,
        short_summary=short_summary,
        new_thing=new_thing,
        problem_solved=problem_solved,
        why_it_matters=why_it_matters,
    )


def _split_sentences(text: str) -> list[str]:
    normalized = " ".join(text.split())
    parts: list[str] = []
    start = 0
    for index, char in enumerate(normalized):
        if char in ".!?" and index + 1 < len(normalized) and normalized[index + 1] == " ":
            parts.append(normalized[start : index + 1].strip())
            start = index + 2
    tail = normalized[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def _first_sentence_matching(sentences: list[str], needles: tuple[str, ...], *, default: str) -> str:
    for sentence in sentences:
        lowered = sentence.lower()
        if any(needle in lowered for needle in needles):
            return sentence
    return default
