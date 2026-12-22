import os
from pathlib import Path

import mysql.connector
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from mysql.connector import Error as MySQLError

BASE_DIR = Path(__file__).resolve().parent


def load_env_file(path):
    """Load KEY=VALUE lines into the environment without overriding existing values."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file(BASE_DIR / ".env")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "course-notice-board-dev")


TEAM_MEMBERS = [
    {
        "number": "Member 1",
        "name": "Mohamed Nasr",
        "role": "Application & Database",
        "stage": "Flask Web App & MySQL Schema",
    },
    {
        "number": "Member 2",
        "name": "Ziad Ahmed",
        "role": "VM Engineer",
        "stage": "Stage 1 — Virtual Machine Deployment",
    },
    {
        "number": "Member 3",
        "name": "Ahmed Abdelaziz",
        "role": "Container Engineer",
        "stage": "Stage 2 — Docker & Compose Deployment",
    },
    {
        "number": "Member 4",
        "name": "Ahmed Mohamed",
        "role": "Kubernetes Engineer",
        "stage": "Stage 3 — Minikube Deployment",
    },
    {
        "number": "Member 5",
        "name": "Amir Ramy",
        "role": "Hybrid & Comparison Lead",
        "stage": "Stage 4 — Hybrid Architecture & Measurements",
    },
]


def db_settings():
    return {
        "host": os.environ.get("DB_HOST", "127.0.0.1"),
        "port": int(os.environ.get("DB_PORT", "3306")),
        "user": os.environ.get("DB_USER", "root"),
        "password": os.environ.get("DB_PASSWORD", "admin123"),
        "database": os.environ.get("DB_NAME", "notice_board"),
        "connection_timeout": 5,
    }


def get_db_connection():
    return mysql.connector.connect(**db_settings())


def fetch_announcements(search_query=""):
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    try:
        if search_query:
            pattern = f"%{search_query}%"
            cursor.execute(
                "SELECT id, title, content, created_at "
                "FROM announcements "
                "WHERE title LIKE %s OR content LIKE %s "
                "ORDER BY created_at DESC, id DESC",
                (pattern, pattern),
            )
        else:
            cursor.execute(
                "SELECT id, title, content, created_at "
                "FROM announcements ORDER BY created_at DESC, id DESC"
            )
        return cursor.fetchall()
    finally:
        cursor.close()
        db.close()


def count_announcements():
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM announcements")
        return cursor.fetchone()[0]
    finally:
        cursor.close()
        db.close()


def fetch_announcement(notice_id):
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, title, content, created_at "
            "FROM announcements WHERE id = %s",
            (notice_id,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        db.close()


def insert_announcement(title, content):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO announcements (title, content) VALUES (%s, %s)",
            (title, content),
        )
        db.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        db.close()


def update_announcement(notice_id, title, content):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute(
            "UPDATE announcements SET title = %s, content = %s WHERE id = %s",
            (title, content, notice_id),
        )
        db.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        db.close()


def delete_announcement(notice_id):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute("DELETE FROM announcements WHERE id = %s", (notice_id,))
        db.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        db.close()


def validate_notice_form(title, content):
    """Return a validation error message for a notice form, or None when valid."""
    if not title or not content:
        return "Title and announcement details are both required."
    if len(title) > 255:
        return "The title must be 255 characters or fewer."
    return None


@app.route("/")
def home():
    search_query = request.args.get("q", "").strip()
    try:
        announcements = fetch_announcements(search_query)
    except MySQLError as error:
        return render_template("db_error.html", error=error), 503
    return render_template(
        "index.html",
        announcements=announcements,
        search_query=search_query,
    )


@app.route("/add", methods=["GET", "POST"])
def add_notice():
    form = {"title": "", "content": ""}

    if request.method == "POST":
        form["title"] = request.form.get("title", "").strip()
        form["content"] = request.form.get("content", "").strip()
        error_msg = validate_notice_form(form["title"], form["content"])

        if error_msg:
            flash(error_msg, "error")
        else:
            try:
                notice_id = insert_announcement(form["title"], form["content"])
            except MySQLError as error:
                return render_template("db_error.html", error=error), 503
            flash("Announcement published.", "success")
            return redirect(url_for("view_notice", notice_id=notice_id))

    return render_template("add_notice.html", form=form)


@app.route("/announcement/<int:notice_id>")
def view_notice(notice_id):
    try:
        notice = fetch_announcement(notice_id)
    except MySQLError as error:
        return render_template("db_error.html", error=error), 503
    if notice is None:
        abort(404)
    return render_template("announcement.html", notice=notice)


@app.route("/announcement/<int:notice_id>/edit", methods=["GET", "POST"])
def edit_notice(notice_id):
    try:
        notice = fetch_announcement(notice_id)
    except MySQLError as error:
        return render_template("db_error.html", error=error), 503
    if notice is None:
        abort(404)

    form = {"title": notice["title"], "content": notice["content"]}

    if request.method == "POST":
        form["title"] = request.form.get("title", "").strip()
        form["content"] = request.form.get("content", "").strip()
        error_msg = validate_notice_form(form["title"], form["content"])

        if error_msg:
            flash(error_msg, "error")
        else:
            try:
                update_announcement(notice_id, form["title"], form["content"])
            except MySQLError as error:
                return render_template("db_error.html", error=error), 503
            flash("Announcement updated.", "success")
            return redirect(url_for("view_notice", notice_id=notice_id))

    return render_template("edit_notice.html", notice=notice, form=form)


@app.route("/announcement/<int:notice_id>/delete", methods=["POST"])
def remove_notice(notice_id):
    try:
        deleted = delete_announcement(notice_id)
    except MySQLError as error:
        return render_template("db_error.html", error=error), 503
    if not deleted:
        abort(404)
    flash("Announcement deleted.", "success")
    return redirect(url_for("home"))


@app.route("/about")
def about():
    total_notices = None
    db_ok = False
    try:
        total_notices = count_announcements()
        db_ok = True
    except MySQLError:
        db_ok = False
    return render_template(
        "about.html",
        team_members=TEAM_MEMBERS,
        total_notices=total_notices,
        db_ok=db_ok,
    )


@app.route("/health")
def health():
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        db.close()
    except MySQLError:
        return {"status": "database unavailable"}, 503
    return {"status": "ok"}


@app.errorhandler(404)
def not_found(_error):
    return render_template("not_found.html"), 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host="0.0.0.0", port=port, debug=debug)
