import os
import sqlite3

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

# Keep the database next to this file so it works no matter where the app is started from.
app.config.setdefault(
    "DATABASE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")
)


def get_db_connection():
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def get_task_or_404(conn, task_id):
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if task is None:
        conn.close()
        abort(404)
    return task


def read_form():
    """Return (title, description, error) from the submitted form."""
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    error = None if title else "Title is required."
    return title, description, error


@app.route("/")
def index():
    conn = get_db_connection()
    tasks = conn.execute("SELECT * FROM tasks ORDER BY completed, id").fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=("GET", "POST"))
def add_task():
    if request.method == "POST":
        title, description, error = read_form()
        if error:
            return render_template("add.html", error=error,
                                   title=title, description=description), 400

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO tasks (title, description) VALUES (?, ?)",
            (title, description)
        )
        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/edit/<int:id>", methods=("GET", "POST"))
def edit_task(id):
    conn = get_db_connection()
    task = get_task_or_404(conn, id)

    if request.method == "POST":
        title, description, error = read_form()
        if error:
            conn.close()
            return render_template("edit.html", task=task, error=error), 400

        conn.execute(
            "UPDATE tasks SET title=?, description=? WHERE id=?",
            (title, description, id)
        )
        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    conn.close()
    return render_template("edit.html", task=task)


# State-changing actions use POST so links can't be triggered by crawlers,
# link previews or browser prefetching.
@app.route("/delete/<int:id>", methods=("POST",))
def delete_task(id):
    conn = get_db_connection()
    get_task_or_404(conn, id)
    conn.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/complete/<int:id>", methods=("POST",))
def complete_task(id):
    """Toggle a task between completed and pending."""
    conn = get_db_connection()
    task = get_task_or_404(conn, id)
    conn.execute(
        "UPDATE tasks SET completed = ? WHERE id=?",
        (0 if task["completed"] else 1, id)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


create_table()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1")
