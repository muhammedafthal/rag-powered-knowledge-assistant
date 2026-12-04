from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

vector_database = QdrantClient(path="./qdrant_storage")

if not vector_database.collection_exists("documents"):
    vector_database.create_collection("documents", vectors_config=VectorParams(size=384, distance=Distance.COSINE))

def store_points(points):
    vector_database.upsert(
        collection_name="documents",
        wait=True,
        points=points
    )