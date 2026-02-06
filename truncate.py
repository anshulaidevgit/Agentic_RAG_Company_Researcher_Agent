import os
from dotenv import load_dotenv
from pinecone import Pinecone

# --------------------------------------------------
# ENV
# --------------------------------------------------
load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "glassdoor-data"

if not PINECONE_API_KEY:
    raise ValueError("❌ PINECONE_API_KEY missing")

# --------------------------------------------------
# INIT
# --------------------------------------------------
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(INDEX_NAME)

# --------------------------------------------------
# FLUSH INDEX
# --------------------------------------------------
def flush_index():
    print(f"⚠️ Deleting ALL vectors from index: {INDEX_NAME}")
    
    index.delete(delete_all=True)

    print("✅ Index flushed successfully (all vectors deleted)")

# --------------------------------------------------
# RUN
# --------------------------------------------------
if __name__ == "__main__":
    flush_index()