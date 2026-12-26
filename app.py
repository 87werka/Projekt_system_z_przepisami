import os
import sqlite3

from flask import Flask, render_template, abort, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

def get_db_connection():
    connection = sqlite3.connect("recipes.db")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def get_current_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    connection = get_db_connection()

    user = connection.execute(
        "SELECT id, username, email, role FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    connection.close()

    return user

@app.context_processor
def inject_user():
    return {"current_user": get_current_user()}

def check_admin():
    user = get_current_user()

    if user is None or user["role"] != "admin":
        abort(403)

@app.route("/")
def home():
    search = request.args.get("search", "").strip()
    connection = get_db_connection()

    if search:
        recipes = connection.execute(
            "SELECT * FROM recipes WHERE name LIKE ?",
            ("%" + search + "%",)
        ).fetchall()
    else:
        recipes = connection.execute("SELECT * FROM recipes").fetchall()

    connection.close()
    return render_template("index.html", recipes=recipes, search=search)

@app.route("/recipe/<slug>")
def recipe(slug):
    connection = get_db_connection()
    recipe = connection.execute("SELECT * FROM recipes WHERE slug = ?", (slug,)).fetchone()
    connection.close()
    if recipe is None:
        abort(404)
    return render_template("recipe.html", recipe=recipe)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            return render_template("register.html", error="Uzupełnij wszystkie pola.")

        if len(password) < 8:
            return render_template("register.html", error="Hasło musi zawierać co najmniej 8 znaków.")

        password_hash = generate_password_hash(password)

        connection = get_db_connection()

        try:
            connection.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, password_hash)
            )
            connection.commit()

        except sqlite3.IntegrityError:
            return render_template("register.html", error="Nazwa użytkownika lub adres e-mail są już zajęte.")

        finally:
            connection.close()
        return render_template("register.html", success="Konto zostało utworzone.")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        connection.close()

        if user is None or not check_password_hash(user["password_hash"], password):
            return render_template("login.html", error="Nieprawidłowy e-mail lub hasło.")

        session.clear()
        session["user_id"] = user["id"]

        return redirect(url_for("home"))

    return render_template("login.html")

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/add-recipe")
def add_recipe():
    check_admin()
    return "Dodawanie przepisu"

if __name__ == "__main__":
    app.run(debug=True)