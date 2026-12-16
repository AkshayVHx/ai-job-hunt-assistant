"""Turn short texts (skills) into number vectors so we can compare meaning."""
import os

import numpy as np
from dotenv import load_dotenv

load_dotenv()

# If this name stops working, check aistudio.google.com for the current embedding model.
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")
BATCH_SIZE = 100  # the API accepts a limited number of texts per request


def embed_texts(texts: list[str]) -> np.ndarray:
    """Return an array of shape (len(texts), dimensions)."""
    if not texts:
        return np.zeros((0, 0))

    from google import genai
    from google.genai import types

    api_key = os.getenv("HUNT_API_KEY") or os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    vectors = []
    for start in range(0, len(texts), BATCH_SIZE):
        batch = texts[start:start + BATCH_SIZE]
        result = client.models.embed_content(
            model=EMBED_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(task_type="SEMANTIC_SIMILARITY"),
        )
        vectors.extend(e.values for e in result.embeddings)
    return np.array(vectors, dtype=float)