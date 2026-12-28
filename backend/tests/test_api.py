"""Pruebas de integración: API completa con MySQL."""
from concurrent.futures import ThreadPoolExecutor

import pytest

from app import db

ESPACIO = {"nombre": "Sala Test", "tipo": "Sala", "capacidad": 20, "ubicacion": "Bloque T"}


@pytest.fixture(scope="module")
def espacio_id(api, admin):
    return api.post("/api/espacios", json=ESPACIO, headers=admin).json()["id"]


def reserva(espacio_id, **cambios):
    return {"espacio_id": espacio_id, "motivo": "Clase de prueba", "fecha": "2035-03-10", "hora_inicio": "08:00",
            "hora_fin": "10:00", "asistentes": 10, **cambios}


# Autenticación y permisos
def test_401_con_clave_incorrecta(api):
    assert api.post("/api/auth/login", json={"correo": "admin@reservaaula.test", "clave": "mala"}).status_code == 401


def test_401_sin_token(api):
    assert api.get("/api/reservas").status_code == 401


def test_403_si_un_estudiante_crea_un_espacio(api, estudiante):
    assert api.post("/api/espacios", json=ESPACIO, headers=estudiante).status_code == 403


# Espacios
def test_201_al_crear_espacio(api, admin):
    r = api.post("/api/espacios", json={**ESPACIO, "nombre": "Sala Nueva"}, headers=admin)
    assert r.status_code == 201
    assert r.json()["nombre"] == "Sala Nueva"


def test_400_con_espacio_invalido(api, admin):
    r = api.post("/api/espacios", json={"nombre": "A"}, headers=admin)
    assert r.status_code == 400
    assert set(r.json()["detalles"]) == {"nombre", "tipo", "capacidad", "ubicacion"}


def test_409_con_nombre_repetido(api, admin, espacio_id):
    assert api.post("/api/espacios", json=ESPACIO, headers=admin).status_code == 409


def test_200_al_actualizar_espacio(api, admin, espacio_id):
    r = api.put(f"/api/espacios/{espacio_id}", json={**ESPACIO, "capacidad": 25}, headers=admin)
    assert (r.status_code, r.json()["capacidad"]) == (200, 25)


def test_200_al_guardar_espacio_sin_cambios(api, admin, espacio_id):
    actual = api.get(f"/api/espacios/{espacio_id}").json()
    assert api.put(f"/api/espacios/{espacio_id}", json=actual, headers=admin).status_code == 200


def test_404_si_el_espacio_no_existe(api):
    assert api.get("/api/espacios/99999").status_code == 404


# Reservas
def test_flujo_completo_de_una_reserva(api, estudiante, espacio_id):
    creada = api.post("/api/reservas", json=reserva(espacio_id), headers=estudiante)
    assert creada.status_code == 201
    assert creada.json()["hora_inicio"] == "08:00"
    ruta = f"/api/reservas/{creada.json()['id']}"

    editada = api.put(ruta, json=reserva(espacio_id, hora_fin="11:00"), headers=estudiante)
    assert (editada.status_code, editada.json()["hora_fin"]) == (200, "11:00")

    assert api.delete(ruta, headers=estudiante).status_code == 200
    assert api.get(ruta, headers=estudiante).status_code == 404


def test_409_si_el_horario_se_cruza(api, estudiante, admin, espacio_id):
    api.post("/api/reservas", json=reserva(espacio_id, fecha="2035-03-11"), headers=estudiante)
    cruzada = reserva(espacio_id, fecha="2035-03-11", hora_inicio="09:00", hora_fin="11:00")
    assert api.post("/api/reservas", json=cruzada, headers=admin).status_code == 409


def test_solo_se_guarda_una_de_cinco_reservas_simultaneas(api, admin, espacio_id):
    datos = reserva(espacio_id, fecha="2035-04-01")
    with ThreadPoolExecutor(5) as hilos:
        estados = list(hilos.map(lambda _: api.post("/api/reservas", json=datos, headers=admin).status_code, range(5)))
    assert sorted(estados) == [201, 409, 409, 409, 409]


def test_400_si_supera_la_capacidad(api, estudiante, espacio_id):
    r = api.post("/api/reservas", json=reserva(espacio_id, fecha="2035-05-01", asistentes=100), headers=estudiante)
    assert r.status_code == 400
    assert "asistentes" in r.json()["detalles"]


def test_403_si_la_reserva_es_de_otra_persona(api, admin, estudiante, espacio_id):
    ajena = api.post("/api/reservas", json=reserva(espacio_id, fecha="2035-06-01"), headers=admin).json()["id"]
    assert api.get(f"/api/reservas/{ajena}", headers=estudiante).status_code == 403


def test_409_al_eliminar_un_espacio_con_reservas(api, admin, espacio_id):
    api.post("/api/reservas", json=reserva(espacio_id, fecha="2035-07-01"), headers=admin)
    assert api.delete(f"/api/espacios/{espacio_id}", headers=admin).status_code == 409


# Errores generales
def test_400_si_el_json_esta_mal_formado(api):
    r = api.post("/api/auth/login", content="{mal", headers={"Content-Type": "application/json"})
    assert r.status_code == 400


def test_500_sin_exponer_detalles_internos(api, monkeypatch):
    def fallar(*_):
        raise RuntimeError("fallo interno")

    monkeypatch.setattr(db, "_abrir", fallar)
    r = api.get("/api/espacios")
    assert (r.status_code, r.json()) == (500, {"error": "Error interno del servidor"})
