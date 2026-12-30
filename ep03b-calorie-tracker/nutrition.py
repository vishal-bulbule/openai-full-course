import base64, os, sys
from openai import OpenAI
from pydantic import BaseModel

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
DETAIL = os.getenv("IMAGE_DETAIL", "low")          # low = fewer image tokens, high = more detail, more cost
PRICE_IN, PRICE_OUT = 0.10, 0.50                   # gpt-6-luna, $ per 1M tokens (pricing page, 2026-11-24)


class Food(BaseModel):
    name: str
    portion: str            # e.g. "1 cup", "2 slices"
    calories: int
    protein_g: int
    carbs_g: int
    fat_g: int


class Meal(BaseModel):
    foods: list[Food]
    total_calories: int
    confidence_note: str


INSTRUCTIONS = """You estimate nutrition from a meal photo for a calorie-tracking app.
List each food you can see with a realistic portion and its calories and macros.
If you are unsure about a portion, say what was hard to judge in confidence_note.
If there is no food in the photo, return an empty list and 0 calories."""

client = OpenAI(timeout=30)


def analyze(image_bytes, mime="image/jpeg"):
    url = f"data:{mime};base64," + base64.b64encode(image_bytes).decode()
    r = client.responses.parse(
        model=MODEL,
        instructions=INSTRUCTIONS,
        text_format=Meal,
        input=[{"role": "user", "content": [
            {"type": "input_text", "text": "What is in this meal?"},
            {"type": "input_image", "image_url": url, "detail": DETAIL},
        ]}],
    )
    u = r.usage
    cost = (u.input_tokens * PRICE_IN + u.output_tokens * PRICE_OUT) / 1_000_000
    print(f"[usage] detail={DETAIL}: {u.input_tokens} in / {u.output_tokens} out = ${cost:.6f}", flush=True)
    return r.output_parsed


if __name__ == "__main__":         # test the AI part alone: python nutrition.py meals/<photo>.jpg
    meal = analyze(open(sys.argv[1], "rb").read())
    for f in meal.foods:
        print(f"  {f.calories:>5} kcal  {f.name} ({f.portion})")
    print(f"  {meal.total_calories:>5} kcal  TOTAL")
    print(f"  note: {meal.confidence_note}")
    print("== DONE ==")
