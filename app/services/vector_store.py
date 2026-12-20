from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, Filter, FieldCondition, MatchValue, FilterSelector

vector_database = QdrantClient(path="./qdrant_storage")

if not vector_database.collection_exists("documents"):
    vector_database.create_collection("documents", vectors_config=VectorParams(size=384, distance=Distance.COSINE))

def store_points(points):
    vector_database.upsert(
        collection_name="documents",
        wait=True,
        points=points
    )


def search_points(query_vector):
    points = vector_database.query_points(
        collection_name="documents",
        query=query_vector,
        limit=3,
        with_payload=True,
        score_threshold=0.25
    )

    return points.points


def document_exists(file_hash):
    matching_records = vector_database.scroll(
        collection_name="documents",
        scroll_filter=Filter(must=[
            FieldCondition(
                key="file_hash",
                match=MatchValue(value=file_hash)
            )
        ]),
        limit=1
    )

    return bool(matching_records[0])


def delete_document_points(document_id):
    vector_database.delete(
        "documents",
        points_selector=FilterSelector(filter=Filter(must=[
            FieldCondition(
                key="document_id",
                match=MatchValue(value=document_id)
            )
        ]))
    )


def get_all_documents():
    first_request = True
    offset = None
    documents = {}

    while first_request or offset is not None:
        all_stored_points = vector_database.scroll(
            collection_name="documents",
            with_payload=True,
            offset=offset,
        )

        stored_points = all_stored_points[0]

        for points in stored_points:
            point = points.payload
            document_id = point["document_id"]

            if document_id not in documents:
                documents[document_id] = {
                    "document_id": document_id,
                    "file_name": point["file_name"]
                }

        offset = all_stored_points[1]
        first_request = False

    return list(documents.values())


