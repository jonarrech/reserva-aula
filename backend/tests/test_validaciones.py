# Pruebas de las validaciones y las contraseñas
from datetime import datetime

import pytest
from pydantic import ValidationError

from app import modelos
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


def test_rechaza_una_fecha_pasada(monkeypatch):
    assert campos_con_error(Reserva, {**RESERVA, "fecha": "2020-01-01"}) == ["fecha"]
    # mismo día a las 9:00, la reserva es desde las 8:00
    monkeypatch.setattr(modelos, "ahora_colombia", lambda: datetime(2035, 5, 10, 9, 0))
    assert campos_con_error(Reserva, RESERVA) == ["hora_inicio"]
    assert Reserva(**{**RESERVA, "hora_inicio": "09:30"}).hora_inicio == "09:30"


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
