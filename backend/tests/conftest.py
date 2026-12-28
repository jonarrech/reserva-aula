"""Las pruebas usan una base aparte (reservaaula_pruebas) para no tocar tus datos."""
import os
import sys
from pathlib import Path

os.environ["DB_NAME"] = "reservaaula_pruebas"
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app


@pytest.fixture(scope="session")
def api():
    conexion = db._abrir()
    conexion.cursor().execute("DROP DATABASE IF EXISTS reservaaula_pruebas")
    conexion.close()
    with TestClient(app, raise_server_exceptions=False) as cliente:
        yield cliente


def entrar(api, correo, clave):
    token = api.post("/api/auth/login", json={"correo": correo, "clave": clave}).json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def admin(api):
    return entrar(api, "admin@reservaaula.test", "Admin123*")


@pytest.fixture(scope="session")
def estudiante(api):
    return entrar(api, "estudiante@reservaaula.test", "Estudiante123*")
