"""Initialize ChromaDB vector store for CareerKundi."""

import chromadb
from chromadb.config import Settings

CHROMA_HOST = "vector_db"
CHROMA_PORT = 8000
COLLECTION_NAME = "careerkundi_knowledge"


def init_chroma() -> None:
    """Initialize ChromaDB client and collection."""
    client = chromadb.HttpClient(
        host=CHROMA_HOST,
        port=CHROMA_PORT,
        settings=Settings(allow_reset=True, anonymized_telemetry=False),
    )
    
    # Create or get collection
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "CareerKundi RAG knowledge base"},
    )
    
    print(f"Collection '{COLLECTION_NAME}' initialized.")
    print(f"Document count: {collection.count()}")


if __name__ == "__main__":
    init_chroma()
