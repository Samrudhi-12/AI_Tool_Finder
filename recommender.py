"""Explainable lexical NLP retrieval over a curated tool catalog."""
import json
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_PATH = Path(__file__).parent / "data" / "tools.json"
ALIASES = {
    r"\bpptx?\b|\bpower\s?point\b|\bslideshow\b": "presentation slides slide deck",
    r"\bvoice\s?over\b|\btts\b|\bnarrate\b": "voiceover text to speech narration",
    r"\bminutes of meeting\b|\bmeeting recap\b": "meeting transcript notes summarize",
    r"\bpdfs?\b": "pdf documents",
    r"\bexcel\b|\bcsvs?\b": "spreadsheet csv data",
    r"\bbug(s)?\b|\berror(s)?\b": "debug programming error",
    r"\bphoto(s)?\b|\bpicture(s)?\b": "image pictures",
    r"\bpaper(s)?\b|\bliterature review\b": "research papers sources",
    r"\bno[ -]?code\b": "without code beginner",
    r"\bproofreading\b": "proofread grammar spelling",
    r"\bworkflow(s)?\b": "workflow automate automation",
}

def expand(text):
    result = text.lower()
    for pattern, replacement in ALIASES.items():
        if re.search(pattern, text.lower()):
            result += " " + replacement
    return result

class ToolFinder:
    def __init__(self, data_path=DATA_PATH):
        self.tools = json.loads(Path(data_path).read_text(encoding="utf-8"))
        corpus = [expand(" ".join([t["name"], t["category"], t["description"], *t["tasks"]])) for t in self.tools]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1,2), sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform(corpus)

    def recommend(self, query, category=None, limit=5):
        query = query.strip()
        if not query:
            return []
        vector = self.vectorizer.transform([expand(query)])
        scores = cosine_similarity(vector, self.matrix).ravel()
        result = []
        for index in sorted(range(len(scores)), key=lambda i: (-scores[i], self.tools[i]["name"])):
            tool = self.tools[index]
            if (category and tool["category"] != category) or scores[index] < .07:
                continue
            # Give the user an actual example use case from the catalog,
            # rather than hallucinating a bespoke explanation.
            tasks = self.vectorizer.transform([expand(task) for task in tool["tasks"]])
            best = int(cosine_similarity(vector, tasks).ravel().argmax())
            result.append({**tool, "score": round(float(scores[index]), 3),
                           "matched_task": tool["tasks"][best]})
            if len(result) >= limit:
                break
        return result
