import os
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec

load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
if not PINECONE_API_KEY:
    raise ValueError("❌ PINECONE_API_KEY not found")

pc = Pinecone(api_key=PINECONE_API_KEY)

INDEX_NAME = "glassdoor-data"  # ✅ hyphen, not underscore
DIMENSION = 1536
METRIC = "cosine"

existing_indexes = [idx.name for idx in pc.list_indexes()]

if INDEX_NAME not in existing_indexes:
    pc.create_index(
        name=INDEX_NAME,
        dimension=DIMENSION,
        metric=METRIC,
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )
    print(f"✅ Index '{INDEX_NAME}' created successfully.")
else:
    print(f"ℹ️ Index '{INDEX_NAME}' already exists.")

index = pc.Index(INDEX_NAME)
print(f"🔗 Connected to index: {INDEX_NAME}")