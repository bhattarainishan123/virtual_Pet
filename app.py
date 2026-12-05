import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from flask import Flask, render_template, redirect, url_for, request, send_file, flash, session
import db
from datetime import datetime, timezone
app = Flask(__name__)
app.secret_key = "hangry-pets-dev-key"

@app.template_filter("localtime")
def localtime(utc_text):
    utc_time = datetime.strptime(utc_text, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    return utc_time.astimezone().strftime("%b %d, %I:%M %p")


CARE_RULES = {
    "Feed": {"hunger": 20, "happiness": -5, "energy": 0, "xp": 10, "msg": "munched happily 🍖"},
    "Play": {"hunger": -5, "happiness": 20, "energy": -15, "xp": 15, "msg": "had an energetic session 🎾"},
    "Sleep": {"hunger": -5, "happiness": 0, "energy": 30, "xp": 5, "msg": "took a nap. 😴"},

}

def clamp(value):
    return max(0, min(100, value))

def do_care(action):
    if "user_id" not in session:
        return redirect(url_for("login"))
    pet = db.get_pet(session["user_id"])
    if pet is None:
        return redirect(url_for("adopt"))
    if action == "Play" and pet["energy"] < 15:
        flash(f"{pet['name']} is too tired to play. Try Sleep 😴", "danger")
        return redirect(url_for("pet"))

    rule = CARE_RULES[action]
    if action == "Play":
        hunger_change = rule["hunger"] * pet["hunger_rate"]
        happiness_change = rule["happiness"] * pet["happiness_rate"]
        energy_change = rule["energy"] * pet["energy_rate"]
    else:
        hunger_change = rule["hunger"]
        happiness_change = rule["happiness"]
        energy_change = rule["energy"]

    hunger = clamp(pet["hunger"] + hunger_change)
    happiness = clamp(pet["happiness"] + happiness_change)
    energy = clamp(pet["energy"] + energy_change)
    xp = pet["xp"] + round(rule["xp"]* pet["xp_multiplier"])
    level = pet["level"]

    message = f"{pet['name']} {rule['msg']}"
    if xp >= level *100:
        xp -= level *100
        level += 1
        message += f" Level up! Now level {level} ⭐"

    db.update_pet(pet["id"], hunger, happiness, energy, xp, level)
    db.add_activity(pet["id"], action)
    flash(message)
    return redirect(url_for("pet"))

@app.route("/")
def pet():
    if "user_id" not in session:
        return redirect(url_for("login"))

    my_pet = db.get_pet(session["user_id"])
    if my_pet is None:
        flash("You don't have a pet yet. You have to Adopt one.")
        return redirect(url_for("adopt"))
    activity = db.get_recent_activity(my_pet["id"])
    return render_template("pet.html", pet=my_pet, activity=activity)


@app.route("/adopt", methods=["GET", "POST"])
def adopt():
    if "user_id" not in session:
        flash("Please log in first.", "danger")
        return redirect(url_for("login"))

    if db.get_pet(session["user_id"]):
        flash("You already have a pet! 🐾")
        return redirect(url_for("pet"))
    
    if request.method == "POST":
        species_id = request.form["species"]
        name = request.form["pet_name"].strip()
        db.adopt_pet(session["user_id"], species_id, name)
        flash(f"Welcome home, {name} 🎉")
        return redirect(url_for("pet"))

    candidates = db.adoption_candidates()
    return render_template("adopt.html", candidates=candidates)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        user = db.check_login(username, password)
        if user is None:
            flash("Wrong username or password.", "danger")
            return redirect(url_for("login"))
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash(f"Welcome back, {user['username']}! 👋")
        return redirect(url_for("pet"))
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        user_id = db.create_user(username, password)
        if user_id is None:
            flash("That username is taken. Try another one.", "danger")
            return redirect(url_for("signup"))
        session["user_id"] = user_id
        session["username"] = username
        flash(f"Welcome, {username}! Now adopt your first pet. 🐾")
        return redirect(url_for("adopt"))
    return render_template("signup.html")

@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("login"))
    my_pet = db.get_pet(session["user_id"])
    if my_pet is None:
        return redirect(url_for("adopt"))
    activity = db.get_recent_activity(my_pet["id"], limit=10)
    return render_template("history.html", pet=my_pet, activity=activity)


@app.route("/care-chart.png")
def care_chart():
    if "user_id" not in session:
        return redirect(url_for("login"))
    my_pet = db.get_pet(session["user_id"])
    if my_pet is None:
        return redirect(url_for("adopt"))

    care_counts = db.get_care_counts(my_pet["id"])
    actions = list(care_counts.keys())
    counts = list(care_counts.values())
    colors = ["#D9622B", "#B07A06", "#2F6BB3"]

    fig, ax = plt.subplots(figsize=(5, 3.5))
    bars = ax.bar(actions, counts, color=colors, width=0.6)
    ax.bar_label(bars, padding=3)
    ax.set_ylabel("Number of actions")
    ax.spines[["top", "right"]].set_visible(False)

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight")
    plt.close(fig)
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png")

@app.route("/feed", methods=["POST"])
def feed():
    return do_care("Feed")

@app.route("/play", methods=["POST"])
def play():
   return do_care("Play")

@app.route("/sleep", methods=["POST"])
def sleep():
    return do_care("Sleep")

@app.route("/logout")
def logout():
    session.clear()
    flash("You logged out.")
    return redirect(url_for("login"))

