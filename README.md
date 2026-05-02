# AI Paper Researcher

A small command-line researcher for newly released papers. It fetches recent papers from trusted sources, summarizes what each paper is about, and calls out the likely new contribution and problem being solved.

Current source:

- arXiv Atom API

Summaries work in two modes:

- OpenAI mode when `OPENAI_API_KEY` is set.
- Local fallback mode when no API key is available.

# 1 Clone this repository
```bash
https://github.com/Abhi-ai2975/AI-paper-resercher.git
```

## Quick Start

```bash
python3 -m ai_paper_researcher --query "large language models" --days 7 --max-results 5
```

## Web App

Start the Python backend:

```bash
python3 -m ai_paper_researcher.web_server --port 8000
```

Start the React frontend in another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL, usually `http://127.0.0.1:5173`.

Build the React app for the Python server to serve directly:

```bash
cd frontend
npm run build
cd ..
python3 -m ai_paper_researcher.web_server --port 8000
```

Then open `http://127.0.0.1:8000`.

With OpenAI summaries:

```bash
export OPENAI_API_KEY="..."
python3 -m ai_paper_researcher --query "retrieval augmented generation" --days 3 --max-results 10
```

Save results as Markdown:

```bash
python3 -m ai_paper_researcher --query "robotics" --days 7 --output report.md
```

## Useful Options

```text
--query             Topic to search.
--category          Optional arXiv category, for example cs.AI, cs.LG, stat.ML.
--days              Only include papers updated within this many days.
--max-results       Number of arXiv results to request.
--include-seen      Include papers already stored in the local seen database.
--seen-db           Path to the seen-paper database.
--output            Write a Markdown report to this file.
--model             OpenAI model name. Defaults to env AI_RESEARCHER_MODEL or gpt-4.1-mini.
```

## Examples

```bash
python3 -m ai_paper_researcher --query "diffusion models" --category cs.CV --days 14
python3 -m ai_paper_researcher --query "agentic ai" --category cs.AI --max-results 20
```

## Project Layout

```text
ai_paper_researcher/
  __main__.py       CLI entry point
  arxiv.py          arXiv fetch and parse logic
  models.py         Paper and summary dataclasses
  report.py         Markdown rendering
  seen.py           Seen-paper persistence
  summarizer.py     OpenAI and local summary logic
```

## 📜 License
This project is licensed under the MIT License - see the LICENSE file for details.
