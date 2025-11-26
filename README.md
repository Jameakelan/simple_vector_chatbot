# VecBot

Lightweight, modular chatbot scaffolding built for modern NLP: vector embeddings, semantic search, tool-based routing, and a clean Python-first architecture. Inspired by ChatterBot, but designed to stay customizable, privacy-friendly, and deployable entirely on your own infrastructure.

## Why VecBot
- Avoid rigid or heavyweight chatbot stacks; keep components small and swappable.
- No hidden costs or third-party dependencies; run offline or on-prem for compliance.
- Built for modern techniques (embeddings, semantic search, tool execution) without giving up simplicity.
- Long-term maintainable for research and production teams that need full ownership.

## Core ideas
- Simple: plain Python packages with clear boundaries; defaults that work locally.
- Modular: plug in your own tools, adapters, and models; swap out vector stores or LLM fallbacks.
- Privacy-first: data stays in your infra; no required cloud calls.
- Sustainable: easy to extend for new domains, media responses, or dialog state handlers.

## Architecture at a glance
- `adapter/`: base adapter plus `ChromaAdapter` for vector storage using HuggingFace embeddings and LangChain-Chroma.
- `corpus/`: YAML corpus loader that normalizes categories, questions, and answers into dataclass statements.
- `loader/model/`: vector model loaders (HuggingFace embeddings, FastText) with a simple loading interface.
- `trainer/`: `VecTrainer` to build a persisted vector store from your corpus.
- `builder/`: converts corpus statements into vector-friendly payloads (e.g., `FasttextBuilder`) for custom retrieval pipelines.
- `classifier/`: picks the right tool for an incoming message; default `IntentClassifier` routes to `ResponseTool`.
- `middleware/`: `Gateway` keeps previous responses handy and orchestrates tool execution.
- `tool/`: sample domain tools (health-data assessment, recommendations, admin switches) ready to be wired into dialog flows.
- `utils/`: helpers for walking corpus directories and converting YAML into a learnable format.
- Additional namespaces (`decorator/`, etc.) are reserved for pipeline composition and extensibility as the framework grows.

![VecBot framework diagram](framework.jpeg)

## Featured use case: kidney disease assistant
- Pre-consultation symptom tracking and intake.
- Post-treatment reminders and follow-ups.
- Nutritional advice and fluid management guidance.
- FAQ answers enriched with media where appropriate.
- Keeps patient data private and secure for healthcare deployments.

## Getting started
1. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies: `pip install -r requirements.txt`
3. Add a YAML corpus (default path: `app/data/corpus`). Each file follows the ChatterBot-style shape:
   ```yaml
   categories:
     - kidney_care
   conversations:
     - - How do I manage fluid intake?
       - Track your daily limit, prefer water, and log any swelling.
   ```
4. Train the vector store:
   ```python
   from trainer.trainer import VecTrainer

   VecTrainer(corpus_path="app/data/corpus").train()
   ```
5. Query it via the adapter:
   ```python
   from adapter.chroma import ChromaAdapter

   adapter = ChromaAdapter(corpus_path="app/data/corpus").load()
   results = adapter.similarity_search("Best snacks for CKD?")
   for doc in results:
       print(doc.page_content, doc.metadata)
   ```
   A tiny starter corpus lives in `app/data/corpus/kidney_faq.yml`.

## Quickstart run
- Install deps and ensure your YAML corpus is under `app/data/corpus`.
- Build/load the vector store and get a response with one command:
  ```bash
  python -m simple_vector_chatbot.quickstart --prompt "Best snacks for CKD?"
  ```
- Optional flags:
  - `--corpus PATH` to point at a different corpus directory.
  - `--skip-train` if you already have the persisted `vec_chrom_db` store and just want to query.

## Testing
- With dependencies installed, run the quickstart wiring checks:
  ```bash
  python -m pytest tests/test_quickstart.py
  ```

## Collaborate
Building privacy-first assistants for healthcare or other regulated domains? Reach out, fork, or extend VecBot with your own tools and deployment stack. Contributions and feedback are welcome.
