"""The two local models, both served by Ollama. Nothing leaves this computer."""

import os

import numpy as np
import ollama

CHAT_MODEL = os.environ.get("WARDMATCH_CHAT_MODEL", "qwen3:4b-instruct-2507-q4_K_M")
EMBED_MODEL = os.environ.get("WARDMATCH_EMBED_MODEL", "qwen3-embedding:0.6b")

# Qwen3-Embedding expects an instruction in front of a query, and none in front of a document.
QUERY = "Instruct: Find the hospital supply article that this order line asks for\nQuery: "


def missing():
    """Names of the models that are not there, or None if Ollama itself does not answer."""
    try:
        installed = {m.model for m in ollama.list().models}
    except (ConnectionError, ollama.ResponseError):
        return None
    return [m for m in (CHAT_MODEL, EMBED_MODEL) if m not in installed]


def embed(texts):
    vectors = []
    for i in range(0, len(texts), 64):
        vectors += ollama.embed(EMBED_MODEL, texts[i : i + 64]).embeddings
    vectors = np.array(vectors, dtype=np.float32)
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def embed_query(text):
    return embed([QUERY + text])[0]


def chat(messages, schema):
    """One answer as JSON. Ollama only lets the model write what the schema allows."""
    response = ollama.chat(
        CHAT_MODEL,
        messages,
        format=schema,
        options={"temperature": 0, "seed": 1, "num_ctx": 4096, "num_predict": 200},
        keep_alive="30m",
    )
    return response.message.content
