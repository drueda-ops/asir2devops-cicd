from flask import Blueprint, jsonify, request, url_for

from .models import Tarea, db

bp = Blueprint("api", __name__)


@bp.errorhandler(404)
def no_encontrada(_e):
    return {"error": "Tarea no encontrada"}, 404


@bp.get("/tareas")
def listar():
    tareas = db.session.scalars(db.select(Tarea).order_by(Tarea.id)).all()
    return jsonify([t.to_dict() for t in tareas])


@bp.post("/tareas")
def crear():
    data = request.get_json(silent=True) or {}
    titulo = str(data.get("titulo", "")).strip()[:120]
    if not titulo:
        return {"error": "El campo 'titulo' es obligatorio"}, 400
    tarea = Tarea(
        titulo=titulo,
        descripcion=str(data.get("descripcion", "")).strip(),
        completada=bool(data.get("completada", False)),
    )
    db.session.add(tarea)
    db.session.commit()
    return tarea.to_dict(), 201, {"Location": url_for("api.obtener", id=tarea.id)}


@bp.get("/tareas/<int:id>")
def obtener(id):
    return db.get_or_404(Tarea, id).to_dict()


@bp.put("/tareas/<int:id>")
def actualizar(id):
    tarea = db.get_or_404(Tarea, id)
    data = request.get_json(silent=True) or {}
    if "titulo" in data:
        titulo = str(data["titulo"]).strip()[:120]
        if not titulo:
            return {"error": "El campo 'titulo' no puede estar vacío"}, 400
        tarea.titulo = titulo
    if "descripcion" in data:
        tarea.descripcion = str(data["descripcion"]).strip()
    if "completada" in data:
        tarea.completada = bool(data["completada"])
    db.session.commit()
    return tarea.to_dict()


@bp.delete("/tareas/<int:id>")
def eliminar(id):
    tarea = db.get_or_404(Tarea, id)
    db.session.delete(tarea)
    db.session.commit()
    return "", 204
