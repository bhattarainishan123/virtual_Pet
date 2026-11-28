import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from flask import Flask, render_template, redirect, url_for, request, send_file, flash, session
import db
app = Flask(__name__)
app.secret_key = "hangry-pets-dev-key"
fake_pet = {
    "name": "Blaze",
    "emoji": "🐉",
    "species": "Dragon",
    "level": 2,
    "xp": 46,
    "hunger": 40,
    "happiness": 28,
    "energy": 10,
}
care_counts = {"Feed": 12, "Play": 7, "Sleep": 9}

@app.route("/")
def pet():
    if "user_id" not in session:
        return redirect(url_for("login"))

    my_pet = db.get_pet(session["user_id"])
    if my_pet is None:
        flash("You don't have a pet yet. You have to Adopt one.")
        return redirect(url_for("adopt"))
    return render_template("pet.html", pet=my_pet)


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

    species = db.get_species()
    return render_template("adopt.html", species=species)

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
    return render_template("history.html", pet=fake_pet, care=care_counts)


@app.route("/care-chart.png")
def care_chart():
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
    flash(fake_pet["name"] + ' munched happily! 🍖')
    return redirect(url_for("pet"))

@app.route("/play", methods=["POST"])
def play():
    flash(fake_pet["name"] + ' had a energetic session! 🎾')
    return redirect(url_for("pet"))

@app.route("/sleep", methods=["POST"])
def sleep():
    flash(fake_pet["name"] + ' took a nap. 😴')
    return redirect(url_for("pet"))

@app.route("/logout")
def logout():
    session.clear()
    flash("You logged out.")
    return redirect(url_for("login"))

