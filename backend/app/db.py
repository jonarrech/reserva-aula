"""Conexión a MySQL y creación de los datos iniciales."""
from contextlib import contextmanager

import pymysql
from pymysql.cursors import DictCursor

from . import config
from .seguridad import cifrar


def _abrir(base=None):
    return pymysql.connect(
        host=config.DB_HOST, port=config.DB_PORT, user=config.DB_USER, password=config.DB_PASSWORD,
        database=base, charset="utf8mb4", cursorclass=DictCursor, connect_timeout=5,
    )


@contextmanager
def cursor():
    """Entrega un cursor. Si todo sale bien confirma los cambios; si algo falla los deshace."""
    conexion = _abrir(config.DB_NAME)
    try:
        with conexion.cursor() as cur:
            yield cur
        conexion.commit()
    except BaseException:
        conexion.rollback()
        raise
    finally:
        conexion.close()


def preparar():
    """Crea la base, las tablas y los datos de ejemplo si todavía no existen."""
    sql = (config.BACKEND / "base_de_datos.sql").read_text(encoding="utf-8")
    sql = "\n".join(linea for linea in sql.splitlines() if not linea.startswith("--"))
    sql = sql.replace("EXISTS reservaaula", f"EXISTS {config.DB_NAME}").replace("USE reservaaula", f"USE {config.DB_NAME}")
    conexion = _abrir()
    try:
        with conexion.cursor() as cur:
            for sentencia in filter(None, map(str.strip, sql.split(";"))):
                cur.execute(sentencia)
    finally:
        conexion.close()

    with cursor() as cur:
        cur.execute("SELECT COUNT(*) AS total FROM usuarios")
        if cur.fetchone()["total"] == 0:
            cur.executemany(
                "INSERT INTO usuarios (nombre, correo, clave_hash, rol) VALUES (%s, %s, %s, %s)",
                [
                    ("Administrador", "admin@reservaaula.test", cifrar(config.CLAVE_ADMIN), "admin"),
                    ("Estudiante Demo", "estudiante@reservaaula.test", cifrar(config.CLAVE_ESTUDIANTE), "estudiante"),
                ],
            )
            cur.executemany(
                "INSERT INTO espacios (nombre, tipo, capacidad, ubicacion) VALUES (%s, %s, %s, %s)",
                [
                    ("Sala 101", "Sala", 30, "Bloque A, piso 1"),
                    ("Laboratorio de Software", "Laboratorio", 24, "Bloque B, piso 2"),
                    ("Laboratorio de Redes", "Laboratorio", 20, "Bloque B, piso 3"),
                    ("Auditorio Principal", "Auditorio", 120, "Bloque C, piso 1"),
                ],
            )
