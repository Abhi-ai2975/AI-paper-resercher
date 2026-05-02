from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
import sys

from .arxiv import ArxivError, fetch_recent_papers
from .report import render_markdown
from .seen import DEFAULT_SEEN_DB, load_seen, save_seen
from .summarizer import summarize_papers


def main(argv: list[str] | None = None) -> int:
    parser = ArgumentParser(description="Find and summarize newly released research papers.")
    parser.add_argument("--query", required=True, help="Topic to search for.")
    parser.add_argument("--category", help="Optional arXiv category, for example cs.AI or cs.LG.")
    parser.add_argument("--days", type=int, default=7, help="Only include papers updated in this many days.")
    parser.add_argument("--max-results", type=int, default=10, help="Number of arXiv results to request.")
    parser.add_argument("--include-seen", action="store_true", help="Include papers already seen before.")
    parser.add_argument("--seen-db", type=Path, default=DEFAULT_SEEN_DB, help="Seen-paper database path.")
    parser.add_argument("--output", type=Path, help="Optional Markdown output file.")
    parser.add_argument("--model", help="OpenAI model name when OPENAI_API_KEY is set.")
    args = parser.parse_args(argv)

    try:
        papers = fetch_recent_papers(
            args.query,
            category=args.category,
            days=args.days,
            max_results=args.max_results,
        )
    except ArxivError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if not args.include_seen:
        seen = load_seen(args.seen_db)
        papers = [paper for paper in papers if paper.paper_id not in seen]

    summaries = summarize_papers(papers, model=args.model)
    report = render_markdown(summaries, args.query)

    if args.output:
        args.output.write_text(report, encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(report)

    save_seen(papers, args.seen_db)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

