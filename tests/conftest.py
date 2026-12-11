import os

import pytest

from app import create_app
from app.models import db


@pytest.fixture
def app():
    # En GitHub Actions TEST_DATABASE_URL apunta a un PostgreSQL real;
    # en local, si no existe, se usa SQLite en memoria.
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "SQLALCHEMY_DATABASE_URI": os.environ.get("TEST_DATABASE_URL", "sqlite://"),
        }
    )
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
