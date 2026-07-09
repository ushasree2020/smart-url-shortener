from flask import Flask, render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import qrcode
import os
import sqlite3
import random
import string
from datetime import datetime

# -----------------------------
# Flask Configuration
# -----------------------------
app = Flask(__name__)
app.secret_key = "url_shortener_secret_key_2026"

DATABASE = "database.db"
# -----------------------------
# Database Connection
# -----------------------------
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# -----------------------------
# Create Database Tables
# -----------------------------
def init_db():

    conn = get_db()
    cur = conn.cursor()

    # Users Table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # URLs Table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS urls(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            original_url TEXT NOT NULL,
            short_code TEXT UNIQUE NOT NULL,
            clicks INTEGER DEFAULT 0,
            created_at TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


# Create database on startup
init_db()
# -----------------------------
# Generate Unique Short Code
# -----------------------------
def generate_code(length=7):
    """
    Generate a unique short code.
    """

    characters = string.ascii_letters + string.digits

    while True:

        code = "".join(random.choice(characters) for _ in range(length))

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "SELECT id FROM urls WHERE short_code=?",
            (code,)
        )

        exists = cur.fetchone()

        conn.close()

        if exists is None:
            return code


# -----------------------------
# Validate URL
# -----------------------------
def validate_url(url):

    url = url.strip()

    if url == "":
        return None

    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    return url
# ==========================================================
# HOME PAGE
# ==========================================================

@app.route("/")
def home():

    if "user_id" not in session:
        return redirect("/login")

    return render_template(
        "index.html",
        username=session["username"]
    )


# ==========================================================
# REGISTER
# ==========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == "" or password == "":

            return render_template(
                "register.html",
                error="All fields are required."
            )

        hashed_password = generate_password_hash(password)

        conn = get_db()
        cur = conn.cursor()

        try:

            cur.execute(
                """
                INSERT INTO users(username,password)
                VALUES(?,?)
                """,
                (
                    username,
                    hashed_password
                )
            )

            conn.commit()

            conn.close()

            return redirect("/login")

        except sqlite3.IntegrityError:

            conn.close()

            return render_template(
                "register.html",
                error="Username already exists."
            )

    return render_template("register.html")


# ==========================================================
# LOGIN
# ==========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            """
            SELECT *
            FROM users
            WHERE username=?
            """,
            (username,)
        )

        user = cur.fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect("/")

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template("login.html")


# ==========================================================
# LOGOUT
# ==========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")
# ==========================================================
# SHORTEN URL
# ==========================================================

@app.route("/shorten", methods=["POST"])
def shorten():

    if "user_id" not in session:
        return redirect("/login")

    # Get URL from form
    original_url = request.form.get("url", "").strip()

    # Validate URL
    original_url = validate_url(original_url)

    if original_url is None:

        return render_template(
            "index.html",
            username=session["username"],
            error="Please enter a valid URL."
        )

    # Generate Unique Code
    short_code = generate_code()

    # Current Date & Time
    created_at = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO urls
        (
            user_id,
            original_url,
            short_code,
            clicks,
            created_at
        )

        VALUES
        (
            ?,?,?,?,?
        )
        """,

        (
            session["user_id"],
            original_url,
            short_code,
            0,
            created_at
        )
    )

    conn.commit()
    conn.close()

    short_url = request.host_url + short_code
    # Generate QR Code
    img = qrcode.make(short_url)

    filename = short_code + ".png" 

    folder = os.path.join("static", "qr")

    os.makedirs(folder, exist_ok=True)

    img.save(os.path.join(folder, filename))
    return render_template(
    "index.html",
    username=session["username"],
    short_url=short_url,
    original_url=original_url,
    qr_image="qr/" + filename
    )
# ==========================================================
# REDIRECT SHORT URL
# ==========================================================

@app.route("/<short_code>")
def redirect_url(short_code):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(

        """
        SELECT *
        FROM urls
        WHERE short_code=?
        """,

        (short_code,)

    )

    url = cur.fetchone()

    if url:

        cur.execute(

            """
            UPDATE urls
            SET clicks = clicks + 1
            WHERE id=?
            """,

            (url["id"],)

        )

        conn.commit()

        conn.close()

        return redirect(url["original_url"])

    conn.close()

    return render_template(

        "index.html",

        username=session.get("username"),

        error="Short URL not found."

    )
# ==========================================================
# DASHBOARD
# ==========================================================

@app.route("/dashboard")
def dashboard():

    # Check if user is logged in
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()
    cur = conn.cursor()

    # Get all URLs created by logged-in user
    cur.execute("""
        SELECT *
        FROM urls
        WHERE user_id=?
        ORDER BY id DESC
    """, (session["user_id"],))

    urls = cur.fetchall()

    # -----------------------------
    # Dashboard Statistics
    # -----------------------------

    # Total URLs
    total_urls = len(urls)

    # Total Clicks
    cur.execute("""
        SELECT SUM(clicks)
        FROM urls
        WHERE user_id=?
    """, (session["user_id"],))

    result = cur.fetchone()

    total_clicks = result[0] if result[0] else 0

    # Most Clicked URL
    cur.execute("""
        SELECT *
        FROM urls
        WHERE user_id=?
        ORDER BY clicks DESC
        LIMIT 1
    """, (session["user_id"],))

    most_clicked = cur.fetchone()

    conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        urls=urls,
        total_urls=total_urls,
        total_clicks=total_clicks,
        most_clicked=most_clicked
    )


# ==========================================================
# DELETE URL
# ==========================================================

@app.route("/delete/<int:url_id>", methods=["POST"])
def delete_url(url_id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM urls
        WHERE id=? AND user_id=?
    """,
    (
        url_id,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect("/dashboard")
# ==========================================================
# CUSTOM 404 ERROR PAGE
# ==========================================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "404.html"
    ), 404


# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":

    init_db()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )