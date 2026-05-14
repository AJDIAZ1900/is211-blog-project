from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DATABASE = "blog.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            content TEXT NOT NULL,
            published_date TEXT NOT NULL,
            user_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    user = conn.execute("SELECT * FROM users WHERE username = ?", ("admin",)).fetchone()
    if user is None:
        conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "password"))

    sample_post = conn.execute("SELECT * FROM posts").fetchone()
    if sample_post is None:
        conn.execute(
            "INSERT INTO posts (title, author, content, published_date, user_id) VALUES (?, ?, ?, ?, ?)",
            (
                "Welcome to My Blog",
                "Admin",
                "This is the first blog post. After logging in, you can add, edit, and delete posts from the dashboard.",
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                1,
            ),
        )

    conn.commit()
    conn.close()


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


@app.route("/")
def index():
    conn = get_db_connection()
    posts = conn.execute("SELECT * FROM posts ORDER BY published_date DESC").fetchall()
    conn.close()
    return render_template("index.html", posts=posts)


@app.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        conn.close()

        if user is None:
            flash("Incorrect username or password.")
        else:
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db_connection()
    posts = conn.execute("SELECT * FROM posts ORDER BY published_date DESC").fetchall()
    conn.close()
    return render_template("dashboard.html", posts=posts)


@app.route("/add", methods=("GET", "POST"))
@login_required
def add_post():
    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        content = request.form["content"]
        published_date = datetime.now().strftime("%Y-%m-%d %H:%M")

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO posts (title, author, content, published_date, user_id) VALUES (?, ?, ?, ?, ?)",
            (title, author, content, published_date, session["user_id"]),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("dashboard"))

    return render_template("add_post.html")


@app.route("/edit/<int:post_id>", methods=("GET", "POST"))
@login_required
def edit_post(post_id):
    conn = get_db_connection()
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()

    if post is None:
        conn.close()
        flash("Post not found.")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        content = request.form["content"]
        conn.execute(
            "UPDATE posts SET title = ?, author = ?, content = ? WHERE id = ?",
            (title, author, content, post_id),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("dashboard"))

    conn.close()
    return render_template("edit_post.html", post=post)


@app.route("/delete/<int:post_id>", methods=("POST",))
@login_required
def delete_post(post_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
