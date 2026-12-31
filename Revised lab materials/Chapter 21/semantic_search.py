
from sentence_transformers import SentenceTransformer


documents = [
    (
        "S001",
        "Application could not acquire a database connection.",
    ),
    (
        "S002",
        "Inventory response exceeded the dependency deadline.",
    ),
    (
        "S003",
        "External service processing took ten seconds.",
    ),
    (
        "S004",
        "Independent database connection probe succeeded.",
    ),
    (
        "S005",
        "User authentication failed because credentials were invalid.",
    ),
    (
        "S006",
        "Application retained a connection while waiting for inventory.",
    ),
]

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2",
    trust_remote_code=False,
)

texts = [text for _, text in documents]

document_vectors = model.encode(
    texts,
    normalize_embeddings=True,
)

query = (
    "Application requests waiting too long "
    "for an external dependency"
)

query_vector = model.encode(
    [query],
    normalize_embeddings=True,
)[0]

scores = document_vectors @ query_vector

ranked = sorted(
    zip(documents, scores),
    key=lambda item: float(item[1]),
    reverse=True,
)

for (eid, text), score in ranked:
    print(f"{eid}  similarity={float(score):.4f}")
    print(f"      {text}")
