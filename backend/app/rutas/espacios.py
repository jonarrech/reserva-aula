from fastapi import APIRouter, Depends

from ..db import cursor
from ..errores import ErrorApi
from ..modelos import TIPOS, Espacio, Id, hoy_colombia
from ..seguridad import solo_admin

rutas = APIRouter(prefix="/api/espacios", tags=["Espacios"])


def buscar(cur, id):
    cur.execute("SELECT * FROM espacios WHERE id = %s", (id,))
    espacio = cur.fetchone()
    if espacio is None:
        raise ErrorApi(404, "El espacio no existe")
    return espacio


@rutas.get("", summary="Listar espacios")
def listar(tipo: str = ""):
    if tipo and tipo not in TIPOS:
        raise ErrorApi(400, "El tipo de espacio no es válido")
    with cursor() as cur:
        if tipo:
            cur.execute("SELECT * FROM espacios WHERE tipo = %s ORDER BY nombre", (tipo,))
        else:
            cur.execute("SELECT * FROM espacios ORDER BY nombre")
        return cur.fetchall()


@rutas.get("/{id}", summary="Ver un espacio y sus horarios ocupados")
def ver(id: Id):
    with cursor() as cur:
        espacio = buscar(cur, id)
        # solo las horas ocupadas, sin mostrar quién reservó
        cur.execute(
            """SELECT CAST(fecha AS CHAR) AS fecha, LEFT(hora_inicio, 5) AS hora_inicio, LEFT(hora_fin, 5) AS hora_fin
               FROM reservas r WHERE espacio_id = %s AND r.fecha >= %s ORDER BY r.fecha, r.hora_inicio""",
            (id, hoy_colombia()),
        )
        return {**espacio, "ocupacion": cur.fetchall()}


@rutas.post("", status_code=201, dependencies=[Depends(solo_admin)], summary="Crear un espacio (admin)")
def crear(datos: Espacio):
    with cursor() as cur:
        cur.execute(
            "INSERT INTO espacios (nombre, tipo, capacidad, ubicacion) VALUES (%s, %s, %s, %s)",
            (datos.nombre, datos.tipo, datos.capacidad, datos.ubicacion),
        )
        return buscar(cur, cur.lastrowid)


@rutas.put("/{id}", dependencies=[Depends(solo_admin)], summary="Actualizar un espacio (admin)")
def actualizar(id: Id, datos: Espacio):
    with cursor() as cur:
        buscar(cur, id)
        cur.execute(
            "UPDATE espacios SET nombre = %s, tipo = %s, capacidad = %s, ubicacion = %s WHERE id = %s",
            (datos.nombre, datos.tipo, datos.capacidad, datos.ubicacion, id),
        )
        return buscar(cur, id)


@rutas.delete("/{id}", dependencies=[Depends(solo_admin)], summary="Eliminar un espacio sin reservas (admin)")
def eliminar(id: Id):
    with cursor() as cur:
        buscar(cur, id)
        cur.execute("DELETE FROM espacios WHERE id = %s", (id,))
    return {"mensaje": "Espacio eliminado"}
