"""Configuración. Cada valor puede cambiarse en el archivo backend/.env"""
import json
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND = Path(__file__).resolve().parent.parent
RAIZ = BACKEND.parent
load_dotenv(BACKEND / ".env")

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "reservaaula")

JWT_SECRET = os.getenv("JWT_SECRET", "clave-solo-para-desarrollo-universitario")
CLAVE_ADMIN = os.getenv("ADMIN_PASSWORD", "Admin123*")
CLAVE_ESTUDIANTE = os.getenv("ESTUDIANTE_PASSWORD", "Estudiante123*")

# CORS: solo el sitio publicado en Firebase puede llamar la API desde otro dominio.
_proyecto = json.loads((RAIZ / ".firebaserc").read_text(encoding="utf-8"))["projects"]["default"]
CORS_ORIGEN = os.getenv("CORS_ORIGIN", f"https://{_proyecto}.web.app")
