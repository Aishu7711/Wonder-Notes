from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "mysecretkey"

# Create database and tables
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Notes table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        note TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

init_db()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )

        conn.commit()
        conn.close()

        return "Registration Successful! User saved."

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password FROM users WHERE username = ?",
            (username,)
        )

        user = cursor.fetchone()

        conn.close()

        if user and check_password_hash(user[0], password):
            session["username"] = username
            return redirect(url_for("dashboard"))

        return "Invalid username or password."

    return render_template("login.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Add note
    if request.method == "POST":
        note = request.form["note"]

        cursor.execute(
            "INSERT INTO notes (username, note) VALUES (?, ?)",
            (username, note)
        )

        conn.commit()

    # Fetch notes
    cursor.execute(
        "SELECT id, note FROM notes WHERE username = ?",
        (username,)
    )

    notes = cursor.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        username=username,
        notes=notes
    )


@app.route("/edit_note/<int:note_id>", methods=["GET", "POST"])
def edit_note(note_id):
    if "username" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":
        updated_note = request.form["note"]

        cursor.execute(
            "UPDATE notes SET note = ? WHERE id = ? AND username = ?",
            (updated_note, note_id, session["username"])
        )

        conn.commit()
        conn.close()

        return redirect(url_for("dashboard"))

    cursor.execute(
        "SELECT note FROM notes WHERE id = ? AND username = ?",
        (note_id, session["username"])
    )

    note = cursor.fetchone()

    conn.close()

    return render_template("edit_note.html", note=note)


@app.route("/delete_note/<int:note_id>")
def delete_note(note_id):
    if "username" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM notes WHERE id = ? AND username = ?",
        (note_id, session["username"])
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("home"))


import os

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )