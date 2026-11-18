# Urban RAG

Visual retrieval over Indian urban planning regulations: ask a question, get an
answer with the exact PDF page as the citation. The system embeds page images
(not text) so tables, maps and flowcharts survive retrieval.

Status: recovered build, code frozen at v2.0.0 (2026-01-30). Nothing here has
been run end-to-end since recovery; the first task is the smoke test in
"Next steps", not a feature. Assets (embeddings.pt, 738 page images) live on
Google Drive, fetched by `tools/fetch_assets.py`.

This file is the only project doc (rules, decisions, progress). README.md is the
public-facing description and must stay accurate when behaviour changes.

## Rules

- No source file may reach 1000 lines. Split at a module boundary, never at line 1000.
- Every commit goes through the gate: `tools/check.sh` (ruff check, ruff format
  --check, mypy, the 1000-line cap, pytest). Commits never use `--no-verify`.
- The gate is wired as a pre-commit hook. On a fresh clone enable it once:

      git config core.hooksPath .githooks

- Planning notes, agent transcripts and run receipts do not live in this repo.
  The April-June 2026 rewrite in tnmy99/urban-planning-rag is exactly what that
  rule prevents: ~20k lines of agent-authored planning next to working code.
- Numbers in docs must match artifacts in the repo. If the manifest says 738
  pages, no document says 3,047 pages are indexed.

## Run, check, deploy

    uv venv .venv && uv pip install -r requirements.txt   # runtime (torch, chromadb)
    uv pip install -r requirements-dev.txt                # gate tooling
    python3 tools/fetch_assets.py      # ~600 MB from Drive into ./data
    echo GEMINI_API_KEY=... > .env
    python3 cli.py "What is FSI for residential zones?"
    tools/check.sh                     # the gate: lint, format, types, size, tests

## Layout

- `cli.py` - query CLI (retrieve-only mode included).
- `src/rag.py` - UrbanPlanningRAG: encode query, two-stage retrieval, Gemini answer.
- `src/indexer_optimized.py` - ChromaDB patch-level indexer (streaming batches).
- `src/api.py` - FastAPI sketch; the query and upload endpoints are not implemented.
- `scripts/embed.py` - PDF to embeddings, adaptive DPI page classifier.
- `data/embeddings/metadata.json` - the 738-page manifest; committed, small, authoritative.
- `docs/` - embedding guide, setup, performance audit.
- `meta/` - repository workflow and structure notes from the original build.

## Model and corpus

- Embeddings: TomoroAI/tomoro-colqwen3-embed-4b, multi-vector, ~8 GB VRAM.
- Index: ChromaDB, patch-level, MaxSim rerank (two-stage: multi-query token
  expansion, then late-interaction rerank).
- Generation: Gemini (google-genai), top-k page images in, cited answer out.
- Corpus: 738 pages - URDPFI vol 1 (447), URDPFI vol 2 (250), SWM 2016 (41).
  The source PDFs are public documents and are not in git.

## History

Imported on 2026-11-18 from tag v2.0.0 of the private repo
tnmy99/urban-planning-rag: code, docs and the metadata manifest, with the
144 MB of source PDFs and the binary index left out. That repo also holds the
April-June 2026 rewrite (Qdrant, hybrid retrieval, agent planning docs), which
is archived as an experiment and is not the base for anything here.

## Next steps

1. Smoke test the recovered build: fetch assets, encode one query, confirm the
   top-ranked page for a known question is the right page.
2. Only then decide what to rebuild: generation quality, the API, a demo front end.
