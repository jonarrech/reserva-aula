"""Contraseñas, tokens JWT y control de acceso."""
import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import config
from .errores import ErrorApi


def _hash(clave, sal):
    return hashlib.scrypt(clave.encode(), salt=sal, n=2**14, r=8, p=1, dklen=32)


def cifrar(clave):
    sal = os.urandom(16)
    return f"{sal.hex()}:{_hash(clave, sal).hex()}"


def comparar(clave, guardada):
    sal, esperado = guardada.split(":")
    return hmac.compare_digest(_hash(clave, bytes.fromhex(sal)), bytes.fromhex(esperado))


def crear_token(usuario):
    datos = {"id": usuario["id"], "nombre": usuario["nombre"], "rol": usuario["rol"]}
    datos["exp"] = datetime.now(timezone.utc) + timedelta(hours=4)
    return jwt.encode(datos, config.JWT_SECRET, algorithm="HS256")


def usuario_actual(credencial: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False))):
    """401: no hay una sesión válida."""
    if credencial is None:
        raise ErrorApi(401, "Debes iniciar sesión")
    try:
        return jwt.decode(credencial.credentials, config.JWT_SECRET, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise ErrorApi(401, "La sesión no es válida o ya venció") from None


def solo_admin(usuario: dict = Depends(usuario_actual)):
    """403: hay sesión, pero el rol no tiene permiso."""
    if usuario["rol"] != "admin":
        raise ErrorApi(403, "Solo el administrador puede hacer esto")
    return usuario
