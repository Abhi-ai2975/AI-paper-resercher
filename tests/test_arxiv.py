from datetime import UTC
import unittest

from ai_paper_researcher.arxiv import parse_arxiv_feed


class ArxivParserTest(unittest.TestCase):
    def test_parse_arxiv_feed_extracts_paper_fields(self):
        xml = b"""<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
          <entry>
            <id>http://arxiv.org/abs/2601.00001v1</id>
            <updated>2026-01-02T03:04:05Z</updated>
            <published>2026-01-01T00:00:00Z</published>
            <title> A New Method for Paper Reading </title>
            <summary> We propose a system. It improves paper triage. </summary>
            <author><name>Ada Lovelace</name></author>
            <category term="cs.AI" scheme="http://arxiv.org/schemas/atom"/>
            <link title="pdf" href="http://arxiv.org/pdf/2601.00001v1" rel="related" type="application/pdf"/>
          </entry>
        </feed>
        """

        papers = parse_arxiv_feed(xml)

        self.assertEqual(len(papers), 1)
        self.assertEqual(papers[0].title, "A New Method for Paper Reading")
        self.assertEqual(papers[0].authors, ("Ada Lovelace",))
        self.assertEqual(papers[0].categories, ("cs.AI",))
        self.assertIs(papers[0].updated.tzinfo, UTC)
        self.assertEqual(papers[0].pdf_url, "http://arxiv.org/pdf/2601.00001v1")


if __name__ == "__main__":
    unittest.main()
