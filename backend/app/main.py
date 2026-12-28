"""Punto de entrada de la API de ReservaAula."""
import mimetypes
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from . import config, db, errores
from .modelos import hoy_colombia
from .rutas import auth, espacios, reservas
from .seguridad import usuario_actual


@asynccontextmanager
async def al_iniciar(_: FastAPI):
    db.preparar()
    yield


app = FastAPI(title="API ReservaAula", version="1.0.0", docs_url="/api/docs", openapi_url="/api/openapi.json",
              redoc_url=None, lifespan=al_iniciar)
app.add_middleware(CORSMiddleware, allow_origins=[config.CORS_ORIGEN], allow_methods=["*"], allow_headers=["*"])
errores.registrar(app)
app.include_router(auth.rutas)
app.include_router(espacios.rutas)
app.include_router(reservas.rutas)


@app.get("/api/salud", tags=["Sistema"], summary="Estado del servicio y de la base de datos")
def salud():
    with db.cursor() as cur:
        cur.execute("SELECT 1")
    return {"estado": "ok", "baseDatos": "conectada"}


@app.get("/api/resumen", tags=["Sistema"], summary="Cifras de la página de inicio")
def resumen(usuario: dict = Depends(usuario_actual)):
    hoy = hoy_colombia()
    with db.cursor() as cur:
        cur.execute(
            """SELECT (SELECT COUNT(*) FROM espacios) AS espacios, COUNT(*) AS reservas,
                      COUNT(CASE WHEN fecha = %s THEN 1 END) AS hoy
               FROM reservas WHERE fecha >= %s AND (%s OR usuario_id = %s)""",
            (hoy, hoy, usuario["rol"] == "admin", usuario["id"]),
        )
        return cur.fetchone()


# En el computador, el mismo servidor entrega la interfaz ya compilada.
WEB = (config.RAIZ / "frontend" / "dist").resolve()
mimetypes.add_type("text/javascript", ".js")  # algunos equipos con Windows lo registran mal


@app.get("/{ruta:path}", include_in_schema=False)
def interfaz(ruta: str):
    if ruta == "api" or ruta.startswith("api/"):
        raise errores.ErrorApi(404, "La ruta no existe")
    archivo = (WEB / ruta).resolve()
    if archivo.is_file() and archivo.is_relative_to(WEB):
        return FileResponse(archivo)
    return FileResponse(WEB / "index.html")
