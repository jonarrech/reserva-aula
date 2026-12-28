from fastapi import APIRouter, Depends

from ..db import cursor
from ..errores import ErrorApi
from ..modelos import Id, Reserva
from ..seguridad import usuario_actual

rutas = APIRouter(prefix="/api/reservas", tags=["Reservas"])

SELECT = """
    SELECT r.id, r.espacio_id, e.nombre AS espacio, r.usuario_id, u.nombre AS usuario, r.motivo,
           CAST(r.fecha AS CHAR) AS fecha, LEFT(r.hora_inicio, 5) AS hora_inicio,
           LEFT(r.hora_fin, 5) AS hora_fin, r.asistentes
    FROM reservas r
    JOIN espacios e ON e.id = r.espacio_id
    JOIN usuarios u ON u.id = r.usuario_id
"""


def buscar(cur, id, usuario):
    """Busca la reserva y comprueba que sea del usuario (el administrador ve todas)."""
    cur.execute(SELECT + "WHERE r.id = %s", (id,))
    reserva = cur.fetchone()
    if reserva is None:
        raise ErrorApi(404, "La reserva no existe")
    if usuario["rol"] != "admin" and reserva["usuario_id"] != usuario["id"]:
        raise ErrorApi(403, "Esta reserva es de otra persona")
    return reserva


def comprobar_disponibilidad(cur, datos, id_actual=0):
    """Reglas de negocio: el espacio existe, hay cupo y el horario está libre."""
    # FOR UPDATE bloquea el espacio para que dos personas no reserven a la vez.
    cur.execute("SELECT capacidad FROM espacios WHERE id = %s FOR UPDATE", (datos.espacio_id,))
    espacio = cur.fetchone()
    if espacio is None:
        raise ErrorApi(404, "El espacio no existe")
    if datos.asistentes > espacio["capacidad"]:
        raise ErrorApi(400, "Datos inválidos", {"asistentes": f"La capacidad máxima es {espacio['capacidad']}"})
    cur.execute(
        """SELECT id FROM reservas
           WHERE espacio_id = %s AND fecha = %s AND id <> %s AND hora_inicio < %s AND hora_fin > %s
           LIMIT 1 FOR UPDATE""",
        (datos.espacio_id, datos.fecha, id_actual, datos.hora_fin, datos.hora_inicio),
    )
    if cur.fetchone():
        raise ErrorApi(409, "El espacio ya está reservado en ese horario")


@rutas.get("", summary="Listar reservas propias (admin: todas)")
def listar(usuario: dict = Depends(usuario_actual)):
    with cursor() as cur:
        cur.execute(
            SELECT + "WHERE %s OR r.usuario_id = %s ORDER BY r.fecha, r.hora_inicio",
            (usuario["rol"] == "admin", usuario["id"]),
        )
        return cur.fetchall()


@rutas.get("/{id}", summary="Ver una reserva")
def ver(id: Id, usuario: dict = Depends(usuario_actual)):
    with cursor() as cur:
        return buscar(cur, id, usuario)


@rutas.post("", status_code=201, summary="Crear una reserva")
def crear(datos: Reserva, usuario: dict = Depends(usuario_actual)):
    with cursor() as cur:
        comprobar_disponibilidad(cur, datos)
        cur.execute(
            """INSERT INTO reservas (espacio_id, usuario_id, motivo, fecha, hora_inicio, hora_fin, asistentes)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (datos.espacio_id, usuario["id"], datos.motivo, datos.fecha, datos.hora_inicio, datos.hora_fin,
             datos.asistentes),
        )
        return buscar(cur, cur.lastrowid, usuario)


@rutas.put("/{id}", summary="Actualizar una reserva")
def actualizar(id: Id, datos: Reserva, usuario: dict = Depends(usuario_actual)):
    with cursor() as cur:
        buscar(cur, id, usuario)
        comprobar_disponibilidad(cur, datos, id)
        cur.execute(
            """UPDATE reservas SET espacio_id = %s, motivo = %s, fecha = %s, hora_inicio = %s, hora_fin = %s,
               asistentes = %s WHERE id = %s""",
            (datos.espacio_id, datos.motivo, datos.fecha, datos.hora_inicio, datos.hora_fin, datos.asistentes, id),
        )
        return buscar(cur, id, usuario)


@rutas.delete("/{id}", summary="Eliminar una reserva")
def eliminar(id: Id, usuario: dict = Depends(usuario_actual)):
    with cursor() as cur:
        buscar(cur, id, usuario)
        cur.execute("DELETE FROM reservas WHERE id = %s", (id,))
    return {"mensaje": "Reserva eliminada"}
