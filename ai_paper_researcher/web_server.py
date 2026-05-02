from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
import argparse
import json
import mimetypes

from .arxiv import ArxivError, fetch_recent_papers
from .models import PaperSummary
from .seen import DEFAULT_SEEN_DB, load_seen, save_seen
from .summarizer import summarize_papers


ROOT_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"


class ResearchHandler(BaseHTTPRequestHandler):
    server_version = "AIPaperResearcher/0.1"

    def do_HEAD(self) -> None:
        if self.path.startswith("/api/health"):
            self.send_response(200)
            self._send_common_headers("application/json")
            self.end_headers()
            return

        self._serve_static(head_only=True)

    def do_OPTIONS(self) -> None:
        self._send_empty(204)

    def do_GET(self) -> None:
        if self.path.startswith("/api/health"):
            self._send_json({"ok": True})
            return

        self._serve_static()

    def do_POST(self) -> None:
        if self.path != "/api/search":
            self._send_json({"error": "Not found"}, status=404)
            return

        try:
            payload = self._read_json()
            summaries = search_papers(payload)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=400)
            return
        except ArxivError as exc:
            self._send_json({"error": str(exc)}, status=502)
            return
        except Exception as exc:
            self._send_json({"error": f"Unexpected server error: {exc}"}, status=500)
            return

        self._send_json({"papers": [_summary_to_dict(summary) for summary in summaries]})

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}")

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}

        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError("Request body must be valid JSON.") from exc

        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")
        return data

    def _serve_static(self, *, head_only: bool = False) -> None:
        path = unquote(self.path.split("?", 1)[0]).lstrip("/")
        if not path:
            path = "index.html"

        requested = (FRONTEND_DIST / path).resolve()
        if not str(requested).startswith(str(FRONTEND_DIST.resolve())):
            self._send_json({"error": "Invalid path"}, status=400)
            return

        if not requested.exists() or requested.is_dir():
            requested = FRONTEND_DIST / "index.html"

        if not requested.exists():
            self._send_json(
                {"error": "Frontend build not found. Run `npm install` and `npm run build` in frontend/."},
                status=404,
            )
            return

        content_type = mimetypes.guess_type(requested.name)[0] or "application/octet-stream"
        data = requested.read_bytes()
        self.send_response(200)
        self._send_common_headers(content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if not head_only:
            self.wfile.write(data)

    def _send_json(self, payload: dict, *, status: int = 200) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self._send_common_headers("application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_empty(self, status: int) -> None:
        self.send_response(status)
        self._send_common_headers("text/plain")
        self.end_headers()

    def _send_common_headers(self, content_type: str) -> None:
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")


def search_papers(payload: dict) -> list[PaperSummary]:
    query = str(payload.get("query", "")).strip()
    if not query:
        raise ValueError("Query is required.")

    category = str(payload.get("category", "")).strip() or None
    days = _bounded_int(payload.get("days", 7), default=7, minimum=1, maximum=365)
    max_results = _bounded_int(payload.get("maxResults", 8), default=8, minimum=1, maximum=50)
    include_seen = bool(payload.get("includeSeen", False))
    mark_seen = bool(payload.get("markSeen", True))
    model = str(payload.get("model", "")).strip() or None

    papers = fetch_recent_papers(query, category=category, days=days, max_results=max_results)
    if not include_seen:
        seen = load_seen(DEFAULT_SEEN_DB)
        papers = [paper for paper in papers if paper.paper_id not in seen]

    summaries = summarize_papers(papers, model=model)
    if mark_seen:
        save_seen(papers, DEFAULT_SEEN_DB)
    return summaries


def _bounded_int(value: object, *, default: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return min(max(parsed, minimum), maximum)


def _summary_to_dict(summary: PaperSummary) -> dict:
    paper = summary.paper
    return {
        "id": paper.paper_id,
        "title": paper.title,
        "authors": list(paper.authors),
        "abstract": paper.abstract,
        "url": paper.url,
        "pdfUrl": paper.pdf_url,
        "published": paper.published.isoformat(),
        "updated": paper.updated.isoformat(),
        "categories": list(paper.categories),
        "source": paper.source,
        "shortSummary": summary.short_summary,
        "newThing": summary.new_thing,
        "problemSolved": summary.problem_solved,
        "whyItMatters": summary.why_it_matters,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the AI Paper Researcher web backend.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    server = ThreadingHTTPServer((args.host, args.port), ResearchHandler)
    print(f"Backend running on http://{args.host}:{args.port}")
    print("API endpoint: POST /api/search")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
