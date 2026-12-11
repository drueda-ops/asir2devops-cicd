import os

import click
from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

from .models import db


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-cambiame"),
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", "sqlite:///tareas.db"),
        SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True},
    )
    if config:
        app.config.update(config)

    db.init_app(app)

    # JSON legible en el navegador, sin reordenar campos y con tildes
    app.json.compact = False
    app.json.sort_keys = False
    app.json.ensure_ascii = False

    from .api import bp as api_bp
    from .web import bp as web_bp

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    # Caddy va delante: respetar X-Forwarded-Proto/Host para que las redirecciones usen https
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    @app.cli.command("init-db")
    def init_db():
        """Crea las tablas si no existen."""
        db.create_all()
        click.echo("Base de datos inicializada")

    @app.cli.command("seed")
    def seed():
        """Carga datos de ejemplo si la tabla está vacía."""
        from .seed import cargar_datos_ejemplo

        n = cargar_datos_ejemplo()
        click.echo(f"Datos de ejemplo insertados: {n}")

    return app
