# AI Tool Finder

**Describe the problem. Discover the right AI tool.**

AI Tool Finder is a task-to-tool recommendation application that lets users describe what they want to accomplish in natural language and discover relevant AI tools. The platform starts with the user's problem rather than requiring them to know a tool name.

## Project overview

The current prototype includes:

- **200 curated tools across 9 categories** with 620 task examples.
- Ranked recommendations using TF-IDF, cosine similarity and curated phrase expansion.
- Category-based filtering, a related use-case explanation and links to provider websites.
- A responsive web interface, a Python FastAPI backend and automated tests.
- Source references and dates for maintaining the catalog.

No paid language model API is required to run this version.

## Example use cases

| User task | Example recommended tools |
|---|---|
| Turn research notes into slides | SlidesAI, Gamma, Plus AI |
| Debug Python code | GitHub Copilot, Cursor, Windsurf |
| Transcribe a team meeting | Otter.ai, Descript |
| Analyze a spreadsheet | Formula Bot, Julius AI, Rows |
| Train a computer vision model | Teachable Machine, Roboflow |

Examples are illustrative; exact ranking depends on the wording and selected category.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI, Uvicorn |
| NLP retrieval | Scikit-learn TF-IDF, cosine similarity, phrase expansion |
| Catalog | JSON |
| Testing | unittest, FastAPI TestClient |
| Deployment configuration | Render |

## Architecture

```mermaid
flowchart LR
    U[User describes a task] --> F[Web interface]
    F --> A[FastAPI]
    A --> N[TF-IDF + cosine similarity]
    D[200-tool JSON catalog] --> N
    N --> R[Ranked results + related use cases]
    R --> F
```

The engine transforms tool descriptions and task examples into TF-IDF vectors. It transforms the user's query the same way, computes cosine similarity, optionally filters by category, and returns the highest-scoring relevant results.

## Run locally

Python 3.11 or 3.12 is recommended for reproducible setup.

Open a terminal in the project directory:

```bash
python -m venv .venv
```

Activate the environment (Windows PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

On macOS/Linux use `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
```

Open http://127.0.0.1:8000 in your browser. Interactive API documentation is available at http://127.0.0.1:8000/docs.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Web interface |
| GET | `/api/tools` | Catalog and categories |
| GET | `/api/recommend?q=...` | Ranked recommendations; optional category and limit parameters |
| GET | `/health` | Service health check |

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Tests cover catalog integrity, 15 illustrative relevance queries, unrelated queries, category filtering and API behavior. The relevance checks are hand-written examples, not an independent evaluation or a claim of production accuracy.

## Deployment

The repository includes a Render configuration. Deploy as a Python web service using:

- Build: `pip install -r requirements.txt`
- Start: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- Health check: `/health`

Choose a hosting plan after reviewing its costs and usage limitations.

**Status:** local prototype tested; public deployment planned.

## Limitations and next milestones

The current recommendation engine is lexical NLP, not a trained deep-learning or embedding model. It can miss paraphrases or return imperfect matches. Tool descriptions are manually curated; provider sources may change, and features and availability are not guaranteed. Similarity is not a measure of tool quality.

Avoid entering confidential information into hosted searches. Query text is transmitted to the application server and may appear in request logs.

Planned improvements:

- Evaluate sentence embeddings against the lexical baseline with held-out queries.
- Expand and maintain catalog sources and pricing information.
- Recommend complementary tools for multi-step workflows.
- Add comparison, feedback and more robust assessment of recommendation quality.

## Project structure

```
app.py             API and routing
recommender.py     NLP ranking
data/tools.json    Tool catalog
static/            Web interface
tests/test_app.py  Integrity, relevance and API checks
render.yaml        Hosting configuration
requirements.txt   Runtime dependencies
```

## About

An educational AI application initiated by **Samrudhi Katariya**, developed with AI-assisted implementation, local testing and iterative improvements.

Licensed under the MIT License when distributed with the repository's LICENSE file.
