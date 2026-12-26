import sqlite3

from flask import Flask, render_template, abort
app = Flask(__name__)

def get_db_connection():
    connection = sqlite3.connect("recipes.db")
    connection.row_factory = sqlite3.Row
    return connection

@app.route("/")
def home():
    connection = get_db_connection()
    recipes = connection.execute("SELECT * FROM recipes").fetchall()
    connection.close()
    return render_template("index.html", recipes=recipes)

@app.route("/recipe/<slug>")
def recipe(slug):
    connection = get_db_connection()
    recipe = connection.execute("SELECT * FROM recipes WHERE slug = ?", (slug,)).fetchone()
    connection.close()
    if recipe is None:
        abort(404)
    return render_template("recipe.html", recipe=recipe)

if __name__ == "__main__":
    app.run(debug=True)