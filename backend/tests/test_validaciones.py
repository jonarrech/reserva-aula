"""Pruebas unitarias: validaciones y contraseñas, sin servidor ni base de datos."""
import pytest
from pydantic import ValidationError

from app.modelos import Espacio, Reserva
from app.seguridad import cifrar, comparar

RESERVA = {"espacio_id": 1, "motivo": "Tutoría de bases", "fecha": "2035-05-10", "hora_inicio": "08:00",
           "hora_fin": "10:00", "asistentes": 10}


def campos_con_error(modelo, datos):
    with pytest.raises(ValidationError) as error:
        modelo(**datos)
    return [e["loc"][0] for e in error.value.errors()]


def test_acepta_una_reserva_correcta():
    assert Reserva(**RESERVA).motivo == "Tutoría de bases"


def test_rechaza_una_fecha_pasada():
    assert campos_con_error(Reserva, {**RESERVA, "fecha": "2020-01-01"}) == ["fecha"]


def test_rechaza_una_fecha_que_no_existe():
    assert campos_con_error(Reserva, {**RESERVA, "fecha": "2035-02-30"}) == ["fecha"]


def test_rechaza_hora_final_anterior_a_la_inicial():
    assert campos_con_error(Reserva, {**RESERVA, "hora_fin": "07:00"}) == ["hora_fin"]


def test_informa_todos_los_campos_invalidos():
    datos = {"nombre": "A", "tipo": "Otro", "capacidad": 0}
    assert campos_con_error(Espacio, datos) == ["nombre", "tipo", "capacidad", "ubicacion"]


def test_guarda_la_clave_cifrada_y_la_compara():
    guardada = cifrar("Secreta1")
    assert "Secreta1" not in guardada
    assert comparar("Secreta1", guardada)
    assert not comparar("otra", guardada)
