from flask import Flask, redirect, render_template, request
from nutrition import analyze

MAX_BYTES = 5 * 1024 * 1024     # cost and abuse guard: big photos are slow and cost more
GOAL = 2000                     # kcal per day
TODAY = []                      # in memory: gone on restart (a real app uses a database)
app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():
    error = None
    if request.method == "POST":
        photo = request.files.get("photo")
        data = photo.read() if photo else b""
        if not photo or not photo.mimetype.startswith("image/"):
            error = "Please upload a photo."
        elif len(data) > MAX_BYTES:
            error = f"That photo is {len(data) / 1024 / 1024:.0f} MB. The limit is 5 MB, so we did not send it."
            print(f"[guard] {photo.filename}: {len(data):,} bytes, rejected before any API call", flush=True)
        else:
            try:
                meal = analyze(data, photo.mimetype)
                TODAY.append({"photo": photo.filename, "meal": meal})
                return redirect("/")
            except Exception as e:
                print(f"[error] {e}", flush=True)     # details stay in our log, not on the page
                error = "Couldn't read that photo. Try another."
    total = sum(m["meal"].total_calories for m in TODAY)
    return render_template("index.html", meals=TODAY, total=total, goal=GOAL, error=error)
