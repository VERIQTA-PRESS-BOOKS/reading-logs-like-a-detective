
from math import sqrt


def cosine_similarity(a, b):
    if len(a) != len(b):
        raise ValueError("Vector dimensions differ")

    dot_product = sum(
        x * y for x, y in zip(a, b)
    )

    norm_a = sqrt(sum(x * x for x in a))
    norm_b = sqrt(sum(y * y for y in b))

    if norm_a == 0 or norm_b == 0:
        raise ValueError("Zero-length vector")

    return dot_product / (norm_a * norm_b)


query = [0.8, 0.6, 0.0]

documents = {
    "dependency_timeout": [0.9, 0.4, 0.1],
    "database_pool_timeout": [0.7, 0.2, 0.6],
    "authentication_failure": [0.0, 0.1, 0.9],
}

ranked = sorted(
    (
        (name, cosine_similarity(query, vector))
        for name, vector in documents.items()
    ),
    key=lambda item: item[1],
    reverse=True,
)

for name, score in ranked:
    print(f"{name:28} {score:.4f}")
