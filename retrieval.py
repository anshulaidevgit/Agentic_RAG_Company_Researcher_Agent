import os
from dotenv import load_dotenv
from pinecone import Pinecone
from openai import OpenAI

# --------------------------------------------------
# ENV SETUP
# --------------------------------------------------
load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

INDEX_NAME = "glassdoor-data"
EMBED_MODEL = "text-embedding-3-small"

pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(INDEX_NAME)

openai_client = OpenAI(api_key=OPENAI_API_KEY)

# --------------------------------------------------
# EMBED QUERY
# --------------------------------------------------
def embed_query(query: str) -> list[float]:
    response = openai_client.embeddings.create(
        model=EMBED_MODEL,
        input=query
    )
    return response.data[0].embedding

# --------------------------------------------------
# SEMANTIC SEARCH
# --------------------------------------------------
def semantic_search(
    query: str,
    top_k: int = 5
):
    query_embedding = embed_query(query)

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
    )

    matches = results.get("matches", [])

    print(f"\n🔍 Query: {query}\n")
    for i, match in enumerate(matches, 1):
        meta = match["metadata"]

        print(f"Result {i}")
        print(f"Score      : {match['score']:.4f}")
        print(f"Company    : {meta.get('company')}")
        print(f"Role       : {meta.get('role')}")
        print(f"Location   : {meta.get('location')}")
        print(f"Timestamp  : {meta.get('timestamp')}")
        # Add more relevant metadata from 'company_research' if needed
        # For now, let's just show the main fields
        print("-" * 60)

    return matches

# --------------------------------------------------
# RUN
# --------------------------------------------------
if __name__ == "__main__":
    semantic_search(
        query="Software Engineer roles at Google in Bangalore",
        top_k=5
    )