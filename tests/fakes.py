"""Fake models, so the notebooks run with no key and no cost.

The fakes sit under llm.py, in place of the real litellm calls. So every call still passes
through llm.py: it is counted, and the settings Claude rejects are removed first.
"""

import hashlib
import json
import os
import re

import litellm
import litellm.main
import numpy as np
import qdrant_client

import llm

CALLS = {"completion": 0, "embedding": 0}
SIZE = llm.EMBEDDING_SIZE


def vector_for(text):
    vector = np.zeros(SIZE)
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        vector[int(hashlib.md5(word.encode()).hexdigest(), 16) % SIZE] += 1
    vector[0] += 0.01
    return (vector / np.linalg.norm(vector)).tolist()


def fake_embedding(**request):
    CALLS["embedding"] += 1
    texts = request["input"]
    rows = [{"object": "embedding", "index": n, "embedding": vector_for(t)} for n, t in enumerate(texts)]
    usage = litellm.Usage(prompt_tokens=len(texts), completion_tokens=0, total_tokens=len(texts))
    return litellm.EmbeddingResponse(model=request["model"], data=rows, usage=usage)


def text_of(message):
    content = message.get("content") or ""
    if isinstance(content, list):
        return " ".join(part.get("text", "") for part in content)
    return content


def reply_for(request):
    messages = request["messages"]
    everything = "\n".join(text_of(m) for m in messages)
    question = text_of(messages[-1])
    if request.get("response_format"):
        if "car park" in question:
            return json.dumps({"text": "I don't know.", "sources": [], "covered": False})
        return json.dumps({"text": "Fact 1 answers this.", "sources": [1], "covered": True})
    if "found nothing in a small restaurant handbook" in question:
        return "main protein"
    if "Action Input" in everything:
        talk = "\n".join(text_of(m) for m in messages if m["role"] != "system")
        observations = re.findall(r"Observation: (.*)", talk)
        if observations:
            return f"Thought: I can answer without using any more tools.\nAnswer: {observations[-1]}"
        user = next(text_of(m) for m in messages if m["role"] == "user")
        return f'Thought: I need our facts.\nAction: green_bites_facts\nAction Input: {{"search": {json.dumps(user)}}}'
    return "A fake answer from the facts."


def fake_completion(**request):
    CALLS["completion"] += 1
    assert "temperature" not in request, "temperature reached the model"
    return litellm.main.completion(
        model=request["model"],
        messages=request["messages"],
        mock_response=reply_for(request),
        stream=request.get("stream", False),
    )


class MemoryQdrant(qdrant_client.QdrantClient):
    def __init__(self, url=None, **settings):
        super().__init__(location=":memory:")


def install(memory_qdrant=True):
    for key in ("ANTHROPIC_API_KEY", "OPENROUTER_API_KEY"):
        os.environ[key] = os.environ.get(key) or "fake-key"
    litellm.completion = llm._metered(fake_completion)
    litellm.embedding = llm._metered(fake_embedding)
    if memory_qdrant:
        qdrant_client.QdrantClient = MemoryQdrant
