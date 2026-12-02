# RAG Fundamentals Workshop

## Objective
By the end, you have a small helper for a made-up restaurant, Green Bites. It finds the right facts for a question and answers from them. It shows which facts it used. Code checks each answer, and the helper says "I don't know." when the facts do not cover the question.

You build it in six short notebooks, one idea at a time.

## Who it is for
- Engineers who are new to language models.
- People who want to build a first search-and-answer system in one sitting.
- You know some Python and can run a command in a terminal.

Not for you if you want a hosted app, or a deep dive into how to tune search in production. This is a set of notebooks you run on your own computer.

## Before you start
- [uv](https://docs.astral.sh/uv/getting-started/installation/), the Python package tool. It installs Python 3.11 for you if you need it.
- [Docker](https://docs.docker.com/get-docker/), to run Qdrant. Qdrant is the database that stores our facts.
- An Anthropic key, `ANTHROPIC_API_KEY`. Notebooks 04 and 05 use Claude to write answers.
- An OpenRouter key, `OPENROUTER_API_KEY`. From notebook 01 on, we turn text into numbers, called embeddings. Claude has no embedding model, so they come from OpenRouter.

Notebook 00 needs no key. Each other notebook prints its own call count and cost at the end.

## Run it
1. Get the code and install the packages.

```bash
git clone https://github.com/learnwithparam/rag-fundamentals-workshop.git
cd rag-fundamentals-workshop
make setup
```

Expect: `Made .env. Paste ANTHROPIC_API_KEY and OPENROUTER_API_KEY into it.`, then uv lists the packages it installed.

2. Open `.env` and paste your two keys after `ANTHROPIC_API_KEY=` and `OPENROUTER_API_KEY=`. Leave `QDRANT_URL` as it is.

Expect: two filled lines. Git never sees this file. It is in `.gitignore`.

3. Run the offline checks. They use fake models, so they cost nothing.

```bash
make check
make test
```

Expect: `check: 0 problems`, then `Ran 5 tests` and `OK`.

4. Start Qdrant.

```bash
make up-infra
curl http://localhost:6333
```

Expect: Docker starts a container named `rag-fundamentals-workshop-qdrant`. The `curl` line prints a short JSON reply that names qdrant and its version.

5. Open JupyterLab.

```bash
make run
```

Expect: JupyterLab opens at http://localhost:8888. You see the six notebooks on the left.

6. Open `00-introduction.ipynb`, then run each notebook in order, top to bottom.

Expect: the last cell of each notebook prints how many model calls it made and about what they cost.

7. Stop Qdrant when you are done.

```bash
make down
```

Expect: Docker stops and removes the container.

To run JupyterLab in Docker too, use `make up` in place of steps 4 and 5. Then run `make logs` to find the JupyterLab link with its token.

Expect: two containers, `rag-fundamentals-workshop-jupyter` and `rag-fundamentals-workshop-qdrant`.

## The picture
![A question is embedded, Qdrant finds close facts, Claude answers from them, and code checks the answer.](docs/images/rag-flow.svg)

Read the picture from left to right. The question is turned into numbers. Qdrant finds the facts with the closest numbers. Claude answers from those facts. Then code checks that the answer cites a fact we found.

```mermaid
flowchart LR
  Question[Customer question] --> Embed[llm.embed]
  Facts[Green Bites facts] --> Chunk[Chunks]
  Chunk --> Embed2[llm.embed]
  Embed2 --> Qdrant[(Qdrant)]
  Embed --> Qdrant
  Qdrant --> Top[Closest facts]
  Top --> Claude[Claude through llm.py]
  Claude --> Check{Cites a fact we found?}
  Check -- yes --> Answer[Answer with sources]
  Check -- no --> Unknown[I don't know.]
```

Every model call goes through one file, `llm.py`. It names the models, reads your keys and counts what each call costs.

A real run: the agent looks up the fact, then searches the web.

![A real run: the agent looks up the fact, then searches the web](docs/images/two-step-agent.png)

## Lessons
| Notebook | Title | What you do |
| --- | --- | --- |
| [00-introduction.ipynb](00-introduction.ipynb) | Why RAG? | See why a model alone gives wrong answers about your business. |
| [01-embeddings.ipynb](01-embeddings.ipynb) | Embeddings: meaning as numbers | Turn menu items into numbers and search them by meaning. |
| [02-vector-stores.ipynb](02-vector-stores.ipynb) | Vector stores: a memory you can search | Store policies in Qdrant, search them, and filter by type. |
| [03-chunking-strategies.ipynb](03-chunking-strategies.ipynb) | Chunking: cutting long files into pieces | Cut a kitchen manual by size and by meaning, and compare. |
| [04-rag-pipeline.ipynb](04-rag-pipeline.ipynb) | RAG pipeline: putting it all together | Build the helper, show its sources and check that each answer cites a fact. |
| [05-agentic-rag-and-tools.ipynb](05-agentic-rag-and-tools.ipynb) | Agentic RAG: letting the model pick a tool | Give an agent our facts and a web search. Rewrite a search once when it finds nothing. |

### Folder structure
```text
00-05 *.ipynb      the lessons, in order
llm.py             the only file that calls a model
env.example        the settings to copy into .env
docker-compose.yml Qdrant, and JupyterLab if you want it in Docker
tests/             offline tests with fake models
scripts/           check.py checks the writing. verify.py runs the notebooks on real models
docs/images/       the picture above
```

## Switch provider
All model names live in `llm.py`. To use other models, set these in `.env`. You do not need to change any code.

```bash
LITELLM_MODEL=openrouter/nvidia/nemotron-3.5-lightning
LITELLM_EMBEDDING_MODEL=openrouter/openai/text-embedding-3-large
```

`LITELLM_MODEL` writes the answers and runs the agent. The default is `anthropic/claude-haiku-5-5`. `LITELLM_EMBEDDING_MODEL` makes the embeddings. The default is `openrouter/openai/text-embedding-3-small`, which gives 1,536 numbers for each text.

Each provider needs its own key in `.env`. For example, `GEMINI_API_KEY` for `gemini/...` models. The commented lines in `env.example` show more.

If you change the embedding model, the number of numbers can change too. Notebook 02 measures the size before it makes its collection. Notebook 04 deletes its old collection first. So both keep working.

## Where to go next
- Take the free course that goes with this workshop: [RAG Fundamentals on learnwithparam.com](https://www.learnwithparam.com/classic/rag-fundamentals).
- Try the tasks and questions at the end of each notebook.
- Add your own facts to notebook 04, then ask questions they do not cover. Watch the check say "I don't know."
