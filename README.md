# Tatvora (तत्वोरा)
Team Tatvora, BharatGen Embeddathon 2026.

A citizen describes a need in their own language and Tatvora shows the government schemes that fit. It only finds and shows stored content; it writes no new text.

## Every model call (model: `param2-embedding`, `POST /v1/embeddings`)
All go through `embed()` in `server.py`.
1. Startup: scheme descriptions (English, Hindi) and example needs, batched and cached in `.cache.json`.
2. Startup: four off-topic sentences, to calibrate the "no confident match" floor.
3. Each search: the user's query, once (skipped if cached).
4. `eval.py`: its test queries, through the same function.

No LLM, other embedding model, re-ranker, speech or translation service is used.

## How it works
Cosine similarity between the query and every stored passage; each scheme takes its best passage. A result is "confident" only if it scores higher than any off-topic sentence did.

## Features
- Type, or speak using the device's own dictation. The product itself makes no speech-model call.
- Script detection by Unicode character ranges (rule-based, not a model).
- Search history (last 20) kept in the browser only; reopening one makes no model call.
- Themed HTML report download, with Save as PDF.

## Run
Python 3.8+, no packages to install: `sh start.sh`, then open http://localhost:8000.
Evaluate: `python3 eval.py` (writes `EVALUATION.md`).

## Limits and credits
13 central schemes, summarised by the team with links to official sites; verify eligibility and amounts there. Indexed text is in English and Hindi. Fonts: Yatra One and Mukta (Google Fonts). Built with AI coding tools.
