import os
from pathlib import Path

from openai import OpenAI

client = OpenAI()
NAME = os.getenv("STORE_NAME", "claims-policies")

FILES = {
    "auto-policy-v1.pdf": {"product": "auto", "version": 1, "effective": "2025-01-01"},
    "auto-policy-v2.pdf": {"product": "auto", "version": 2, "effective": "2026-01-01"},
    "home-policy-v1.pdf": {"product": "home", "version": 1, "effective": "2026-01-01"},
}

store = client.vector_stores.create(
    name=NAME,
    expires_after={"anchor": "last_active_at", "days": 7},  # a test store cleans itself up
)
print(f"vector store {store.id}  name={store.name}")

for name, attributes in FILES.items():
    f = client.vector_stores.files.upload_and_poll(
        vector_store_id=store.id,
        file=Path("policies", name),  # upload + chunk + embed + index, then wait
        attributes=attributes,
        chunking_strategy={"type": "static", "static": {"max_chunk_size_tokens": 400, "chunk_overlap_tokens": 100}},
    )
    print(f"  {name:20} {f.status:10} {f.usage_bytes:6} bytes  {attributes}")

store = client.vector_stores.retrieve(store.id)
print(f"files: {store.file_counts.completed} completed · store size {store.usage_bytes} bytes (first 1 GB free)")
Path("store.txt").write_text(store.id)
print("== DONE == setup")
