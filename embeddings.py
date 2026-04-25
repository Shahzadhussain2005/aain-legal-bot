import os           
import json         
import chromadb     
from chromadb.utils import embedding_functions

CHUNKS_FOLDER = os.path.join(os.path.dirname(__file__), "data", "chunks")
CHROMA_DB_PATH = os.path.join(os.path.dirname(__file__), "embeddings", "chroma_db")
COLLECTION_NAME = "aain_legal_docs"

os.makedirs(CHROMA_DB_PATH, exist_ok=True)

print("AAIN-AI — Building ChromaDB Vector Index")
print("\nLoading embedding model...")

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
print("Embedding model loaded!")

print("\nSetting up ChromaDB...")

client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

try:
    client.delete_collection(COLLECTION_NAME)
    print("Cleared old collection — rebuilding fresh")
except:
    pass

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    embedding_function=embedding_function,
    metadata={"hnsw:space": "cosine"}
)

print(f"ChromaDB ready! Collection: '{COLLECTION_NAME}'")

print("\nLoading chunks from JSON files...")

all_chunks = []
json_files = [f for f in os.listdir(CHUNKS_FOLDER) if f.endswith('.json')]

for json_file in json_files:
    filepath = os.path.join(CHUNKS_FOLDER, json_file)
    with open(filepath, 'r', encoding='utf-8') as f:
        chunks = json.load(f)
    all_chunks.extend(chunks)
    print(f"  Loaded {len(chunks)} chunks from {json_file}")

print(f"\nTotal chunks loaded: {len(all_chunks)}")

print("\nPreparing data for ChromaDB...")
documents = []
metadatas = []
ids = []

for chunk in all_chunks:
    documents.append(chunk["text"])
    metadatas.append({
        "source": chunk["source"],
        "type": chunk["type"],
        "year": chunk["year"],
        "country": chunk["country"],
        "chunk_id": chunk["chunk_id"],
        "char_count": chunk["char_count"]
    })
    clean_source = chunk["source"].replace(" ", "_").replace(",", "")
    unique_id = f"{clean_source}_{chunk['chunk_id']}"
    ids.append(unique_id)

print(f"Prepared {len(documents)} documents for indexing")

print("\nAdding chunks to ChromaDB...")

BATCH_SIZE = 100
total_batches = (len(documents) // BATCH_SIZE) + 1

for i in range(0, len(documents), BATCH_SIZE):
    batch_docs = documents[i:i + BATCH_SIZE]
    batch_meta = metadatas[i:i + BATCH_SIZE]
    batch_ids = ids[i:i + BATCH_SIZE]
    batch_num = (i // BATCH_SIZE) + 1

    print(f"  Processing batch {batch_num}/{total_batches} ({len(batch_docs)} chunks)...")

    collection.add(
        documents=batch_docs,
        metadatas=batch_meta,
        ids=batch_ids
    )

print("\nAll chunks added to ChromaDB!")

print("\nRunning test search to verify index...")

test_results = collection.query(
    query_texts=["fundamental rights of citizens in Pakistan"],
    n_results=3
)

print("\nTest search results for 'fundamental rights':")

for i, (doc, meta) in enumerate(zip(
    test_results["documents"][0],
    test_results["metadatas"][0]
)):
    print(f"\nResult {i+1}:")
    print(f"  Source: {meta['source']}")
    print(f"  Year:   {meta['year']}")
    print(f"  Text preview: {doc[:150]}...")

print(f"\nTotal vectors stored: {collection.count()}")
print(f"Database saved at: {os.path.abspath(CHROMA_DB_PATH)}")
print(f"Collection name: {COLLECTION_NAME}")