import sqlite3
connection = sqlite3.connect("recipes.db")
connection.execute("PRAGMA foreign_keys = ON")

with open("schema.sql", encoding="utf-8") as file:
    connection.executescript(file.read())

count = connection.execute("SELECT COUNT(*) FROM recipes").fetchone()[0]

if count == 0:
    with open("seed.sql", encoding="utf-8") as file:
        connection.executescript(file.read())

connection.commit()
connection.close()