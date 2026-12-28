from fastapi import APIRouter

from ..db import cursor
from ..errores import ErrorApi
from ..modelos import Login
from ..seguridad import comparar, crear_token

rutas = APIRouter(prefix="/api/auth", tags=["Autenticación"])


@rutas.post("/login", summary="Iniciar sesión y obtener un token")
def login(datos: Login):
    with cursor() as cur:
        cur.execute("SELECT * FROM usuarios WHERE correo = %s", (datos.correo.strip(),))
        usuario = cur.fetchone()
    if usuario is None or not comparar(datos.clave, usuario["clave_hash"]):
        raise ErrorApi(401, "Correo o contraseña incorrectos")
    publico = {campo: usuario[campo] for campo in ("id", "nombre", "rol")}
    return {"token": crear_token(usuario), "usuario": publico}
