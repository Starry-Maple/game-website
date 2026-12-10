import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, g

app = Flask(__name__)
app.secret_key = "change-me-in-real-life" #needed for sessions

DATABASE = "users.db"

# ------------------------ Database helpers -------------------------

def get_db():
    """Open a database connection (one per request)."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    """Create the user's table if it doesn't exist yet"""
    db = sqlite3.connect(DATABASE)

    db.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "username TEXT UNIQUE NOT NULL, "
        "powell_points INTEGER DEFAULT 0, "
        "strong_wrists_bought INTEGER DEFAULT 0, "
        "tightened_seals_bought INTEGER DEFAULT 0, "
        "weak_tabs_bought INTEGER DEFAULT 0"
        ")"
    )

    db.commit()
    db.close()
# ---------------- Routes ----------------

@app.route("/")
def home():
    return render_template(
        "index.html", username=session.get("username")
    )

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()

        if not username:
            flash("Please enter a username")
        else:
            db = get_db()
            existing = db.execute(
                "SELECT id FROM users WHERE username = ?", (username,)
            ).fetchone()

            if existing:
                flash("That username is already taken")
            else:
                db.execute("INSERT INTO users (username) VALUES (?)", (username,))
                db.commit()
                flash("Registered! You can now log in.")
                return redirect(url_for("login"))

    return render_template("register.html")
@app.route("/scores", methods=["GET", "POST"])
def scores():

    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        Powellspoints = int(request.form["score1"])
        Strongwrists = int(request.form["score2"])
        Tightenedbelt = int(request.form["score3"])
        Weaktab = int(request.form["score4"])

        db = get_db()

        db.execute(
            "UPDATE users SET Powellspoints = ?, Strongwrists = ?, "
            "Tightenedbelt = ?, Weaktab = ? WHERE username = ?",
            (Powellspoints, Strongwrists, Tightenedbelt, Weaktab, session["username"])
        )

        db.commit()

        flash("Scores updated!")

    user = get_db().execute(
        "SELECT * FROM users WHERE username = ?",
        (session["username"],)
    ).fetchone()

    return render_template("scores.html", user=user)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()

        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

        if user:
            #"logged in" hust means the name is stored in the session
            session["username"] = user["username"]
            return redirect(url_for("home"))
        else:
            flash("No such user. Try registering first.")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)