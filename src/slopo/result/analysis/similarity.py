import numpy as np

from slopo.result.models import SimilarPair


def find_similar_pairs(
    embeddings: dict[int, np.ndarray],
    similarity_threshold: float,
    block_size: int,
) -> list[SimilarPair]:
    unit_ids = list(embeddings.keys())
    n = len(unit_ids)
    if n == 0:
        return []

    matrix = np.stack([embeddings[uid] for uid in unit_ids])
    matrix /= np.linalg.norm(matrix, axis=1, keepdims=True)

    pairs: list[SimilarPair] = []
    for start in range(0, n, block_size):
        end = min(start + block_size, n)
        block = matrix[start:end] @ matrix[start:].T
        matches = np.flatnonzero(block >= similarity_threshold)
        rows, cols = np.divmod(matches, block.shape[1])
        later = cols > rows
        for r, c in zip(rows[later], cols[later]):
            pairs.append(
                SimilarPair(
                    similarity=float(block[r, c]),
                    unit_id_a=unit_ids[start + int(r)],
                    unit_id_b=unit_ids[start + int(c)],
                )
            )

    pairs.sort(key=lambda p: p.similarity, reverse=True)
    return pairs
