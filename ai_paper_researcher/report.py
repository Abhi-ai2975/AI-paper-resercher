from __future__ import annotations

from .models import PaperSummary


def render_markdown(summaries: list[PaperSummary], query: str) -> str:
    lines = [f"# AI Paper Research Report: {query}", ""]

    if not summaries:
        lines.append("No new papers matched this search.")
        return "\n".join(lines) + "\n"

    for index, summary in enumerate(summaries, start=1):
        paper = summary.paper
        authors = ", ".join(paper.authors[:6])
        if len(paper.authors) > 6:
            authors += ", et al."

        lines.extend(
            [
                f"## {index}. {paper.title}",
                "",
                f"- Source: {paper.source}",
                f"- Updated: {paper.updated.date().isoformat()}",
                f"- Authors: {authors or 'Unknown'}",
                f"- Categories: {', '.join(paper.categories) or 'Unknown'}",
                f"- Link: {paper.url}",
            ]
        )
        if paper.pdf_url:
            lines.append(f"- PDF: {paper.pdf_url}")

        lines.extend(
            [
                "",
                f"**Summary:** {summary.short_summary}",
                "",
                f"**New thing:** {summary.new_thing}",
                "",
                f"**Problem solved:** {summary.problem_solved}",
                "",
                f"**Why it matters:** {summary.why_it_matters}",
                "",
            ]
        )

    return "\n".join(lines)

