import hashlib
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


CHROMA_DIR = "vector_db"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
BATCH_SIZE = 8


@lru_cache(maxsize=1)
def get_embeddings():
    print("Loading embedding model...", flush=True)

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": BATCH_SIZE,
        },
    )


def get_collection_name(transcript: str) -> str:
    digest = hashlib.sha256(
        transcript.encode("utf-8")
    ).hexdigest()[:20]

    return f"meeting{digest}"


def build_vector_store(transcript: str) -> Chroma:
    if not transcript or not transcript.strip():
        raise ValueError("Cannot build knowledge base from empty transcript.")

    print("Splitting transcript...", flush=True)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
    )

    chunks = splitter.split_text(transcript)

    if not chunks:
        raise ValueError("No transcript chunks generated.")

    collection_name = get_collection_name(transcript)

    documents = [
        Document(
            page_content=chunk,
            metadata={"chunk_index": i},
        )
        for i, chunk in enumerate(chunks)
    ]

    embeddings = get_embeddings()

    vector_store = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=CHROMA_DIR,
    )

    existing_count = vector_store._collection.count()

    if existing_count == len(documents):
        print("Existing knowledge base found. Reusing it.", flush=True)
        return vector_store

    if existing_count > 0:
        print("Removing incomplete knowledge base...", flush=True)
        vector_store.delete_collection()

        vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=CHROMA_DIR,
        )

    total = len(documents)

    print(f"Creating knowledge base: {total} chunks", flush=True)

    for start in range(0, total, BATCH_SIZE):
        end = min(start + BATCH_SIZE, total)

        print(
            f"Embedding chunks {start + 1} to {end} of {total}...",
            flush=True,
        )

        vector_store.add_documents(
            documents=documents[start:end],
            ids=[
                f"{collection_name}_{i}"
                for i in range(start, end)
            ],
        )

    final_count = vector_store._collection.count()

    if final_count != total:
        raise RuntimeError(
            f"Knowledge base incomplete: expected {total} chunks, "
            f"but stored {final_count}."
        )

    print("Knowledge base created successfully.", flush=True)

    return vector_store


def load_vector_store(transcript: str) -> Chroma:
    collection_name = get_collection_name(transcript)

    return Chroma(
        collection_name=collection_name,
        embedding_function=get_embeddings(),
        persist_directory=CHROMA_DIR,
    )


def get_retriever(vector_store: Chroma, k: int = 4):
    return vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": k,
            "fetch_k": 12,
            "lambda_mult": 0.5,
        },
    )