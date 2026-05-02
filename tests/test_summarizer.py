from datetime import UTC, datetime
import os
import unittest
from unittest.mock import patch

from ai_paper_researcher.models import Paper
from ai_paper_researcher.summarizer import summarize_papers


class SummarizerTest(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    def test_local_summary_without_api_key(self):
        paper = Paper(
            paper_id="paper-1",
            title="Test Paper",
            authors=("Researcher",),
            abstract=(
                "We propose a novel retrieval method. "
                "It solves the challenge of noisy evidence selection. "
                "The method improves accuracy on benchmarks."
            ),
            url="https://example.test/paper",
            pdf_url=None,
            published=datetime(2026, 1, 1, tzinfo=UTC),
            updated=datetime(2026, 1, 2, tzinfo=UTC),
            categories=("cs.AI",),
        )

        summaries = summarize_papers([paper])

        self.assertEqual(summaries[0].paper, paper)
        self.assertIn("novel retrieval method", summaries[0].new_thing)
        self.assertIn("noisy evidence selection", summaries[0].problem_solved)


if __name__ == "__main__":
    unittest.main()
