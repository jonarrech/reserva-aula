"""Errores de la API: siempre se responden en JSON y con el código HTTP correcto."""
import logging

import pymysql
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


class ErrorApi(Exception):
    def __init__(self, estado, mensaje, detalles=None):
        self.estado = estado
        self.mensaje = mensaje
        self.detalles = detalles


def _json(estado, mensaje, detalles=None):
    cuerpo = {"error": mensaje}
    if detalles:
        cuerpo["detalles"] = detalles
    return JSONResponse(cuerpo, status_code=estado)


def registrar(app: FastAPI):
    @app.exception_handler(ErrorApi)
    def error_api(_: Request, e: ErrorApi):
        return _json(e.estado, e.mensaje, e.detalles)

    @app.exception_handler(RequestValidationError)
    def datos_invalidos(_: Request, e: RequestValidationError):
        detalles = {}
        for error in e.errors():
            if error["type"] == "json_invalid":
                return _json(400, "El cuerpo de la petición no es JSON válido")
            campo = str(error["loc"][-1])
            propio = error["type"] == "value_error"
            detalles[campo] = error["msg"].removeprefix("Value error, ") if propio else "Falta o no es válido"
        return _json(400, "Datos inválidos", detalles)

    @app.exception_handler(HTTPException)
    def error_http(_: Request, e: HTTPException):
        mensajes = {404: "La ruta no existe", 405: "Método no permitido"}
        return _json(e.status_code, mensajes.get(e.status_code, "La petición no es válida"))

    @app.exception_handler(pymysql.err.IntegrityError)
    def error_integridad(_: Request, e: pymysql.err.IntegrityError):
        if e.args[0] == 1062:
            return _json(409, "Ya existe un registro con ese nombre")
        if e.args[0] == 1451:
            return _json(409, "No se puede eliminar: tiene reservas asociadas")
        return _interno(e)

    @app.exception_handler(Exception)
    def error_interno(_: Request, e: Exception):
        return _interno(e)


def _interno(e):
    logging.getLogger("uvicorn.error").error("Error no previsto: %r", e)
    return _json(500, "Error interno del servidor")
