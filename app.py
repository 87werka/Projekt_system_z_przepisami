import sqlite3

from flask import Flask, render_template
app = Flask(__name__)

def get_db_connection():
    connection = sqlite3.connect("recipes.db")
    connection.row_factory = sqlite3.Row
    return connection

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/recipe")
def recipe():
    return render_template("recipe.html")

if __name__ == "__main__":
    app.run(debug=True)