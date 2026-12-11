from .models import Tarea, db

DATOS_EJEMPLO = [
    ("Instalar Docker en el VPS", "Docker Engine + plugin compose en sauron", True),
    ("Configurar Caddy", "Proxy inverso con HTTPS automático (Let's Encrypt)", True),
    ("Registrar dominio asir2devops.com", "Registros A para @, www y api", True),
    ("Crear repositorio en GitHub", "Código de la app Flask + workflow", True),
    ("Pipeline CI", "Lint con ruff y tests con pytest contra PostgreSQL", True),
    ("Publicar imagen en GHCR", "Etiquetas latest y sha", True),
    ("Despliegue continuo por SSH", "docker compose pull + up -d en el VPS", True),
    ("Publicar API en api.asir2devops.com", "Subdominio servido por Caddy", False),
    ("Añadir copias de seguridad de PostgreSQL", "pg_dump programado con cron", False),
    ("Monitorizar con Uptime Kuma", "Comprobar /health cada minuto", False),
]


def cargar_datos_ejemplo():
    """Inserta datos de ejemplo solo si la tabla está vacía. Devuelve cuántos insertó."""
    if db.session.scalar(db.select(db.func.count()).select_from(Tarea)):
        return 0
    for titulo, descripcion, completada in DATOS_EJEMPLO:
        db.session.add(Tarea(titulo=titulo, descripcion=descripcion, completada=completada))
    db.session.commit()
    return len(DATOS_EJEMPLO)
