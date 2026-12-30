# Ep 4: Build your first AI app, a calorie tracker

[Watch the video](https://www.youtube.com/watch?v=3HmBHCKeA1k&list=PLcYZxFosviVI)

A small Flask web app. You upload a meal photo, the model returns the foods,
portions, calories and macros as a fixed Pydantic shape, and the page adds them
up against a daily goal.

| File | What it does |
|---|---|
| `nutrition.py` | The AI part: photo in, `Meal` object out (`responses.parse` with an image) |
| `app.py` | The web part: upload form, 5 MB size guard, today's total |
| `templates/index.html` | The page |
| `meals/` | Four test photos, including one with no food in it |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python nutrition.py meals/healthy-cucumber-salad.jpg   # test the AI part alone
flask --app app run                                    # then open http://127.0.0.1:5000
```

On macOS use `127.0.0.1`, not `localhost`: AirPlay Receiver also listens on port 5000.

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` | no | `gpt-6-luna` |
| `IMAGE_DETAIL` | no | `low` (`high` uses about 3x the input tokens) |

## Cost and cleanup

About $0.0003 per photo at `detail=low`. Meals are kept in memory only and are
gone when you stop the server. The numbers are estimates, not dietary advice.
