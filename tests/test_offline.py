"""Offline tests: no key, no cost. Run them with: make test"""

import ast
import importlib
import socket
import unittest
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = sorted(ROOT.glob("[0-9][0-9]-*.ipynb"))
PACKAGES = [
    "llm", "dotenv", "pydantic", "numpy", "qdrant_client", "llama_index.core",
    "llama_index.llms.litellm", "llama_index.embeddings.litellm",
    "llama_index.vector_stores.qdrant", "llama_index.tools.duckduckgo", "jupyterlab",
]

# Extra cells, added after each notebook, that test its logic with the fakes.
CHECKS = {
    "04-rag-pipeline.ipynb": """
assert problems_with(Answer(text="We open at 9am.", sources=[1], covered=True), retrieved=2) == []
assert problems_with(Answer(text="We open at 9am.", sources=[], covered=True), retrieved=2)
assert problems_with(Answer(text="We open at 9am.", sources=[3], covered=True), retrieved=2)
assert problems_with(Answer(text="Sure, we have parking.", sources=[], covered=False), retrieved=2)
assert problems_with(Answer(text=NOT_KNOWN, sources=[], covered=False), retrieved=2) == []
""",
    "05-agentic-rag-and-tools.ipynb": """
asked = []


def rewrite(search):
    asked.append(search)
    return "zzz"


assert green_bites_facts("qqq") == "Our facts do not cover this."
assert asked == ["qqq"], asked
assert llm.METER.calls == fakes.CALLS["completion"] + fakes.CALLS["embedding"]
""",
}


def qdrant_is_running():
    try:
        socket.create_connection(("localhost", 6333), timeout=1).close()
        return True
    except OSError:
        return False


def run_with_fakes(path):
    book = nbformat.read(path, as_version=4)
    memory = not qdrant_is_running()
    setup = f"import sys\nsys.path.insert(0, 'tests')\nimport fakes\nfakes.install(memory_qdrant={memory})"
    book.cells.insert(0, nbformat.v4.new_code_cell(setup))
    if path.name in CHECKS:
        book.cells.append(nbformat.v4.new_code_cell(CHECKS[path.name]))
    NotebookClient(book, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
    return "\n".join(
        output.get("text", "")
        for cell in book.cells if cell.cell_type == "code"
        for output in cell.outputs
    )


class Offline(unittest.TestCase):
    def test_notebooks_are_valid_and_compile(self):
        for path in NOTEBOOKS:
            book = nbformat.read(path, as_version=4)
            nbformat.validate(book)
            for cell in book.cells:
                if cell.cell_type == "code":
                    self.assertEqual(cell.outputs, [], path.name)
                    self.assertIsNone(cell.execution_count, path.name)
                    compile(cell.source, path.name, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)

    def test_packages_import(self):
        for name in PACKAGES:
            importlib.import_module(name)

    def test_every_notebook_runs_with_fake_models(self):
        for path in NOTEBOOKS:
            with self.subTest(path.name):
                run_with_fakes(path)

    def test_answers_are_checked(self):
        output = run_with_fakes(ROOT / "04-rag-pipeline.ipynb")
        self.assertIn("fact 7 was never retrieved", output)
        self.assertIn("Customer: What time do you close on Saturday?\nHelper: Fact 1 answers this.", output)
        self.assertIn("Customer: Do you have a car park?\nHelper: I don't know.", output)
        self.assertEqual(output.count("Check: passed"), 2)

    def test_search_is_rewritten_once(self):
        output = run_with_fakes(ROOT / "05-agentic-rag-and-tools.ipynb")
        self.assertIn("Rewrite: 'what fungus is in your food' became 'main protein'", output)
        self.assertIn("oyster mushrooms", output)
        self.assertIn("Tool call: green_bites_facts", output)
        self.assertIn("Answer: Green Bites is at 123 Plant Way", output)


if __name__ == "__main__":
    unittest.main()
