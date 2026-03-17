from flask import Flask, request, redirect, render_template
import sqlite3
import random
import string

app = Flask(__name__)

def generate_short_code():
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(6))


def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS urls(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        short_code TEXT,
        long_url TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


@app.route("/", methods=["GET","POST"])
def index():

    if request.method == "POST":

        long_url = request.form["long_url"]
        short_code = generate_short_code()

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
        "INSERT INTO urls (short_code,long_url) VALUES (?,?)",
        (short_code,long_url)
        )

        conn.commit()
        conn.close()

        short_url = request.host_url + short_code

        return render_template("index.html", short_url=short_url)

    return render_template("index.html")


@app.route("/<short_code>")
def redirect_url(short_code):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
    "SELECT long_url FROM urls WHERE short_code=?",
    (short_code,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return redirect(result[0])
    else:
        return "URL not found"


if __name__ == "__main__":
    app.run(debug=True)