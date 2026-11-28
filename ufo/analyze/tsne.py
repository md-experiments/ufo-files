"""The t-SNE behind the map of sighting accounts, run in its own short-lived
process (see ``signatures.layout``).

Importing scikit-learn costs ~95 MB that the web process would otherwise hold
until it restarts, and the distance matrix grows with the square of the
accounts. Run as a script this reads the normalised account matrix
(``np.save`` format) on stdin and writes the positions to stdout; it imports
nothing from ``ufo``, so the child stays small and starts fast.
"""
from __future__ import annotations

import io
import sys

import numpy as np


def tsne(xn: np.ndarray, perplexity: float, seed: int) -> np.ndarray:
    from sklearn.manifold import TSNE

    dist = np.clip(1 - xn @ xn.T, 0, None)
    np.fill_diagonal(dist, 0)
    return TSNE(n_components=2, metric="precomputed", init="random", random_state=seed,
                perplexity=perplexity).fit_transform(dist)


def to_bytes(a: np.ndarray) -> bytes:
    buf = io.BytesIO()
    np.save(buf, a, allow_pickle=False)
    return buf.getvalue()


def from_bytes(b: bytes) -> np.ndarray:
    return np.load(io.BytesIO(b), allow_pickle=False)


if __name__ == "__main__":
    pos = tsne(from_bytes(sys.stdin.buffer.read()), float(sys.argv[1]), int(sys.argv[2]))
    sys.stdout.buffer.write(to_bytes(pos))
