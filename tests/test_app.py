"""Catalog integrity, illustrative retrieval benchmark and API checks."""
import unittest
from urllib.parse import urlparse
from fastapi.testclient import TestClient
from app import app, finder

class TestFinder(unittest.TestCase):
    def test_catalog(self):
        tools = finder.tools
        self.assertEqual(len(tools), 200)
        self.assertEqual(len({t["id"] for t in tools}), len(tools))
        self.assertEqual(len({t["name"].casefold() for t in tools}), len(tools))
        self.assertEqual(len({t["category"] for t in tools}), 9)
        for t in tools:
            with self.subTest(tool=t["name"]):
                self.assertGreaterEqual(len(t["tasks"]), 3)
                self.assertEqual(urlparse(t["url"]).scheme, "https")
                self.assertEqual(urlparse(t["source_url"]).scheme, "https")

    def test_benchmark(self):
        # Illustrative relevance labels for the expanded catalog.
        cases = [
            ("create a ppt from my notes", {"gamma","canva","slidesai","slidespeak","popai","plus-ai"}),
            ("fix bugs in python source code", {"copilot","cursor","windsurf","coderabbit","blackbox-ai"}),
            ("transcribe a meeting and generate minutes", {"otter","descript"}),
            ("generate spoken narration for a video", {"elevenlabs","murf","speechify"}),
            ("train a no-code image classifier", {"teachable","roboflow"}),
            ("ask questions about my uploaded pdf", {"notebooklm","claude","askyourpdf","chatpdf","humata"}),
            ("proofread my english email", {"grammarly","wordtune","languagetool","deepl-write"}),
            ("analyze an excel spreadsheet and make charts", {"julius","formula-bot","rows","microsoft-power-bi-copilot"}),
            ("automate workflows between apps", {"zapier","gumloop","microsoft-power-automate","make","n8n"}),
            ("solve derivative and integral equations", {"wolfram","wolfram-mathematica","wolfram-notebook-assistant"}),
            ("turn my podcast into short video clips", {"opusclip","descript","kapwing","veed","pictory"}),
            ("create vector illustrations for my brand", {"recraft","looka","canva","leonardo-ai"}),
            ("find academic papers with evidence for a literature review", {"elicit","consensus","scite","litmaps","researchrabbit","semantic-scholar"}),
            ("build a document retrieval RAG pipeline", {"langchain","haystack","llamaindex","dify"}),
            ("remove a product photo background", {"photoroom","remove-bg","pixlr","clipdrop"}),
        ]
        for query, relevant in cases:
            with self.subTest(query=query):
                hits = finder.recommend(query, limit=3)
                self.assertTrue(relevant & {hit["id"] for hit in hits})

    def test_unrelated_query(self):
        self.assertEqual(finder.recommend("zxqv123 bonkplorf"), [])

    def test_filter(self):
        results = finder.recommend("Python programming", "Coding")
        self.assertTrue(results)
        self.assertTrue(all(t["category"] == "Coding" for t in results))
        self.assertEqual(finder.recommend("Python", "nonexistent"), [])

    def test_api(self):
        client = TestClient(app)
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.get("/health").json(), {"status": "ok"})
        catalog = client.get("/api/tools").json()
        self.assertEqual(len(catalog["tools"]), 200)
        self.assertEqual(len(catalog["categories"]), 9)
        result = client.get("/api/recommend", params={"q":"make presentation slides"})
        self.assertEqual(result.status_code, 200)
        self.assertGreater(len(result.json()["results"]), 0)
        self.assertEqual(client.get("/api/recommend", params={"q":"x"}).status_code, 422)

if __name__ == "__main__":
    unittest.main()
