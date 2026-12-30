from pathlib import Path
from openai import OpenAI

client = OpenAI()
sid = Path("store.txt").read_text().strip()
for f in client.vector_stores.files.list(vector_store_id=sid):
    client.files.delete(f.id)
    print("deleted file", f.id)
client.vector_stores.delete(sid)
print("deleted vector store", sid)
