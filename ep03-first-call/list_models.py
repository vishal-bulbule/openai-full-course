from openai import OpenAI

client = OpenAI()

ids = sorted(m.id for m in client.models.list() if m.id.startswith("gpt-6"))
for model_id in ids:
    print(model_id)
print(f"== {len(ids)} GPT-6 models visible to this key ==")
