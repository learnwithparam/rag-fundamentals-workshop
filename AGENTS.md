# RAG Fundamentals Workshop

Teaching material for a first RAG system, not a product. A learner must be able to clone it and run it.

## Commands
```bash
make setup     # make .env, install packages with uv
make up-infra  # start Qdrant in Docker
make run       # JupyterLab on port 8888
make check     # offline gate: must print "check: 0 problems"
make test      # offline tests: every notebook runs with fake models
make verify    # paid run of every notebook on real models
```

## Layout
- `00-...05-*.ipynb`: the lessons, in order.
- `llm.py`: the only file that names or calls a model. Copied from `curriculum/workshop-kit`. Do not edit it here.
- `scripts/check.py`, `scripts/verify.py`, `.github/workflows/check.yml`: also from the kit. Do not edit.
- `tests/fakes.py`: fake models under `llm.py`, for offline tests.

## Rules
- Never break the first run. If you change setup, run it from a clean clone.
- Notebook outputs in git come only from `make verify`. Clear the outputs of any cell you run by hand.
- `import llm` comes before any LlamaIndex import.
- Do not send `temperature`. Use `schema=` for a fixed shape.
- Plain English, grade 6, no em dashes. Explain in the notebooks and the README, not in code comments.
- Pin what you can. Floors in `pyproject.toml` match `uv.lock`.
- `env.example` lists every variable the code reads.
