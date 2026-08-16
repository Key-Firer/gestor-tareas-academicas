import os
import sqlite3
from datetime import date

from flask import Flask, flash, g, redirect, render_template, request, url_for


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "tareas.sqlite3"),
    )

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    @app.before_request
    def before_request():
        get_db()

    @app.teardown_appcontext
    def close_db(error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.route("/")
    def index():
        stats = get_stats()
        upcoming = query_db(
            """
            SELECT * FROM tasks
            WHERE status != 'Completada'
            ORDER BY due_date ASC, id DESC
            LIMIT 5
            """
        )
        return render_template("index.html", stats=stats, upcoming=upcoming)

    @app.route("/tasks")
    def tasks():
        status = request.args.get("status", "Todas")
        if status == "Todas":
            rows = query_db("SELECT * FROM tasks ORDER BY due_date ASC, id DESC")
        else:
            rows = query_db(
                "SELECT * FROM tasks WHERE status = ? ORDER BY due_date ASC, id DESC",
                [status],
            )
        return render_template("tasks.html", tasks=rows, selected_status=status)

    @app.route("/tasks/new", methods=("GET", "POST"))
    def create_task():
        if request.method == "POST":
            data, error = validate_task_form(request.form)
            if error:
                flash(error, "error")
                return render_template("form.html", task=request.form, action="Crear")

            db = get_db()
            db.execute(
                """
                INSERT INTO tasks(title, subject, due_date, priority, status, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    data["title"],
                    data["subject"],
                    data["due_date"],
                    data["priority"],
                    data["status"],
                    data["notes"],
                ],
            )
            db.commit()
            flash("Tarea registrada correctamente.", "success")
            return redirect(url_for("tasks"))

        return render_template("form.html", task={}, action="Crear")

    @app.route("/tasks/<int:task_id>/edit", methods=("GET", "POST"))
    def edit_task(task_id):
        task = get_task(task_id)
        if request.method == "POST":
            data, error = validate_task_form(request.form)
            if error:
                flash(error, "error")
                return render_template("form.html", task=request.form, action="Actualizar")

            db = get_db()
            db.execute(
                """
                UPDATE tasks
                SET title = ?, subject = ?, due_date = ?, priority = ?, status = ?, notes = ?
                WHERE id = ?
                """,
                [
                    data["title"],
                    data["subject"],
                    data["due_date"],
                    data["priority"],
                    data["status"],
                    data["notes"],
                    task_id,
                ],
            )
            db.commit()
            flash("Tarea actualizada correctamente.", "success")
            return redirect(url_for("tasks"))

        return render_template("form.html", task=task, action="Actualizar")

    @app.route("/tasks/<int:task_id>/complete", methods=("POST",))
    def complete_task(task_id):
        get_task(task_id)
        db = get_db()
        db.execute("UPDATE tasks SET status = 'Completada' WHERE id = ?", [task_id])
        db.commit()
        flash("Tarea marcada como completada.", "success")
        return redirect(url_for("tasks"))

    @app.route("/tasks/<int:task_id>/delete", methods=("POST",))
    def delete_task(task_id):
        get_task(task_id)
        db = get_db()
        db.execute("DELETE FROM tasks WHERE id = ?", [task_id])
        db.commit()
        flash("Tarea eliminada correctamente.", "success")
        return redirect(url_for("tasks"))

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        print("Base de datos inicializada.")

    with app.app_context():
        init_db()

    return app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app_config("DATABASE"),
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
    return g.db


def current_app_config(key):
    from flask import current_app

    return current_app.config[key]


def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            due_date TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            notes TEXT DEFAULT ''
        )
        """
    )
    db.commit()


def query_db(query, args=None):
    return get_db().execute(query, args or []).fetchall()


def get_task(task_id):
    task = get_db().execute("SELECT * FROM tasks WHERE id = ?", [task_id]).fetchone()
    if task is None:
        from flask import abort

        abort(404)
    return task


def get_stats():
    rows = query_db("SELECT status, COUNT(*) AS total FROM tasks GROUP BY status")
    stats = {"Pendiente": 0, "En progreso": 0, "Completada": 0}
    for row in rows:
        stats[row["status"]] = row["total"]
    stats["Total"] = sum(stats.values())
    return stats


def validate_task_form(form):
    title = form.get("title", "").strip()
    subject = form.get("subject", "").strip()
    due_date = form.get("due_date", "").strip()
    priority = form.get("priority", "").strip()
    status = form.get("status", "").strip()
    notes = form.get("notes", "").strip()

    if not title:
        return None, "El título es obligatorio."
    if not subject:
        return None, "La materia es obligatoria."
    if not due_date:
        return None, "La fecha límite es obligatoria."
    try:
        date.fromisoformat(due_date)
    except ValueError:
        return None, "La fecha límite debe tener formato válido."
    if priority not in {"Baja", "Media", "Alta"}:
        return None, "La prioridad seleccionada no es válida."
    if status not in {"Pendiente", "En progreso", "Completada"}:
        return None, "El estado seleccionado no es válido."

    return {
        "title": title,
        "subject": subject,
        "due_date": due_date,
        "priority": priority,
        "status": status,
        "notes": notes,
    }, None


app = create_app()
