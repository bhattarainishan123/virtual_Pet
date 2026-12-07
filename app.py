""" app.py 
This is the main file of our Hangry Pets Website.
It starts the flask app and has all the routes for the page and buttons. Each routes checks if the user is logged in 
uses db.py to read  or save data and then shows the right HTML page
"""

import io
import matplotlib
matplotlib.use("Agg")           # it lets matplotlib draw charts without opening a window
import matplotlib.pyplot as plt
from flask import Flask, render_template, redirect, url_for, request, send_file, flash, session
import db                       # this is our file with all the database functions
from datetime import datetime, timezone
app = Flask(__name__)
app.secret_key = "hangry-pets-dev-key"          # required for the flask so that is can use sessions and flash message.


# This will convert the time saveed in database in UTC to the local time of the user. it is used like this on HTML {{ a.created_at | localtime }}
@app.template_filter("localtime")
def localtime(utc_text):
    utc_time = datetime.strptime(utc_text, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    return utc_time.astimezone().strftime("%b %d, %I:%M %p")


# This shows how pressing the buttons change the stats bar for the pet
# so the positive number means it goes up and negative number go down
# XP is how much xp the pet gets after each click on these button and the msg is a flash message to show what the button does to pet.
CARE_RULES = {
    "Feed": {"hunger": 20, "happiness": -5, "energy": 0, "xp": 10, "msg": "munched happily 🍖"},
    "Play": {"hunger": -5, "happiness": 20, "energy": -15, "xp": 15, "msg": "had an energetic session 🎾"},
    "Sleep": {"hunger": -5, "happiness": 0, "energy": 30, "xp": 5, "msg": "took a nap. 😴"},

}

def clamp(value):                                            # this is to keep the stats bar in between 0 to 100 so it will not go below 0 and above 100.
    return max(0, min(100, value))

def do_care(action):                                        #its a shared logic for the Feed, Play and Sleep buttons. I also save all the changes in database as well
    if "user_id" not in session:                            # only the logged-in users can take care of the pet
        return redirect(url_for("login"))
    pet = db.get_pet(session["user_id"])
    if pet is None:                                         # if user doesnot have pet send them to the adopt page
        return redirect(url_for("adopt"))
    if action == "Play" and pet["energy"] < 15:             # if the pet is too tired it will not play and flash the warning message
        flash(f"{pet['name']} is too tired to play. Try Sleep 😴", "danger")
        return redirect(url_for("pet"))

    rule = CARE_RULES[action]

    # for the play the change depends upon the species own rates 
    # so some animals get tired or hungry faster than others
    if action == "Play":
        hunger_change = rule["hunger"] * pet["hunger_rate"]
        happiness_change = rule["happiness"] * pet["happiness_rate"]
        energy_change = rule["energy"] * pet["energy_rate"]
    else:
        hunger_change = rule["hunger"]
        happiness_change = rule["happiness"]
        energy_change = rule["energy"]

    # Work on new stats and keep the each on between 0 and 100
    hunger = clamp(pet["hunger"] + hunger_change)
    happiness = clamp(pet["happiness"] + happiness_change)
    energy = clamp(pet["energy"] + energy_change)
    xp = pet["xp"] + round(rule["xp"]* pet["xp_multiplier"])            # Add the XP using species Xp multiplier
    level = pet["level"]

    message = f"{pet['name']} {rule['msg']}"
    if xp >= level *100:                                                # level up once the XP reaches level*100.  
        xp -= level *100                                                # If there is extra XP it will carries to next level
        level += 1
        message += f" Level up! Now level {level} ⭐"

    db.update_pet(pet["id"], hunger, happiness, energy, xp, level)       # Save the new stats and record this click in the activity table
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

        #remember who is logged in using the session
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash(f"Welcome back, {user['username']}! 👋")
        return redirect(url_for("pet"))
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():                              # this will create a new account and sends the user to adopt a pet.
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        #create_user hashes the password before saving it.
        #it will return none if the username is already taken
        user_id = db.create_user(username, password)
        if user_id is None:
            flash("That username is taken. Try another one.", "danger")
            return redirect(url_for("signup"))

        #Log the new user
        session["user_id"] = user_id
        session["username"] = username
        flash(f"Welcome, {username}! Now adopt your first pet. 🐾")
        return redirect(url_for("adopt"))
    return render_template("signup.html")

@app.route("/history")
def history():                                  # this is history page it shows the care chart and pets lst 10 action.
    if "user_id" not in session:
        return redirect(url_for("login"))
    my_pet = db.get_pet(session["user_id"])
    if my_pet is None:
        return redirect(url_for("adopt"))
    activity = db.get_recent_activity(my_pet["id"], limit=10)
    return render_template("history.html", pet=my_pet, activity=activity)


@app.route("/care-chart.png")
def care_chart():                           # draw the care this week chart and is made fresh everytime.
    if "user_id" not in session:
        return redirect(url_for("login"))
    my_pet = db.get_pet(session["user_id"])
    if my_pet is None:
        return redirect(url_for("adopt"))

    care_counts = db.get_care_counts(my_pet["id"])              # Count how many time the pet action was done this week using pandas
    actions = list(care_counts.keys())
    counts = list(care_counts.values())
    colors = ["#D9622B", "#B07A06", "#2F6BB3"]

    fig, ax = plt.subplots(figsize=(5, 3.5))                    # draw the bae chart using matplotlib
    bars = ax.bar(actions, counts, color=colors, width=0.6)
    ax.bar_label(bars, padding=3)
    ax.set_ylabel("Number of actions")
    ax.spines[["top", "right"]].set_visible(False)

    buffer = io.BytesIO()                       # Save the chart in memory and send it to the browser as PNG image
    fig.savefig(buffer, format="png", bbox_inches="tight")
    plt.close(fig)                                # close the chart so that it doesnot use up memory
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png")

# The 3 different care buttons and each one uses the shared do_care() function.
@app.route("/feed", methods=["POST"])
def feed():
    return do_care("Feed")

@app.route("/play", methods=["POST"])
def play():
   return do_care("Play")

@app.route("/sleep", methods=["POST"])
def sleep():
    return do_care("Sleep")

@app.route("/logout")               # log the user out by clearing the session and then goes back to login page
def logout():
    session.clear()
    flash("You logged out.")
    return redirect(url_for("login"))

