from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from .models import Tarea, db

bp = Blueprint("web", __name__)


def _datos_formulario():
    return {
        "titulo": request.form.get("titulo", "").strip()[:120],
        "descripcion": request.form.get("descripcion", "").strip(),
        "completada": "completada" in request.form,
    }


# ---------- READ (listado) ----------
@bp.get("/")
def index():
    tareas = db.session.scalars(db.select(Tarea).order_by(Tarea.id.desc())).all()
    return render_template("index.html", tareas=tareas)


# ---------- CREATE ----------
@bp.route("/tareas/nueva", methods=["GET", "POST"])
def nueva():
    if request.method == "POST":
        datos = _datos_formulario()
        if not datos["titulo"]:
            flash("El título es obligatorio", "error")
            return render_template("form.html", tarea=None, form=request.form), 400
        db.session.add(Tarea(**datos))
        db.session.commit()
        flash("Tarea creada", "ok")
        return redirect(url_for("web.index"))
    return render_template("form.html", tarea=None, form={})


# ---------- UPDATE ----------
@bp.route("/tareas/<int:id>/editar", methods=["GET", "POST"])
def editar(id):
    tarea = db.get_or_404(Tarea, id)
    if request.method == "POST":
        datos = _datos_formulario()
        if not datos["titulo"]:
            flash("El título es obligatorio", "error")
            return render_template("form.html", tarea=tarea, form=request.form), 400
        for campo, valor in datos.items():
            setattr(tarea, campo, valor)
        db.session.commit()
        flash("Tarea actualizada", "ok")
        return redirect(url_for("web.index"))
    return render_template("form.html", tarea=tarea, form={})


# ---------- DELETE ----------
@bp.post("/tareas/<int:id>/borrar")
def borrar(id):
    tarea = db.get_or_404(Tarea, id)
    db.session.delete(tarea)
    db.session.commit()
    flash("Tarea eliminada", "ok")
    return redirect(url_for("web.index"))


# ---------- Health check (lo usa el pipeline y Docker) ----------
@bp.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return {"status": "ok", "db": "ok"}
    except SQLAlchemyError:
        db.session.rollback()
        return {"status": "error", "db": "down"}, 503
