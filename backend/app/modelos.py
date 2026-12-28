# Validación de los datos que llegan a la API
import re
from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

from fastapi import Path
from pydantic import BaseModel, ConfigDict, Field, field_validator

TIPOS = ("Sala", "Laboratorio", "Auditorio")
HORA = re.compile(r"([01]\d|2[0-3]):[0-5]\d")
MAX_ID = 2147483647  # máximo de un INT en MySQL
Id = Annotated[int, Path(ge=1, le=MAX_ID)]


def ahora_colombia():
    # hora de Colombia (UTC-5)
    return datetime.now(timezone(timedelta(hours=-5)))


def hoy_colombia():
    return ahora_colombia().date()


def _texto(valor, minimo, maximo):
    valor = valor.strip() if isinstance(valor, str) else ""
    if not minimo <= len(valor) <= maximo:
        raise ValueError(f"Debe tener entre {minimo} y {maximo} caracteres")
    return valor


def _entero(valor, maximo, mensaje):
    if type(valor) is not int or not 1 <= valor <= maximo:
        raise ValueError(mensaje)
    return valor


class Login(BaseModel):
    correo: str = Field(min_length=1, examples=["estudiante@reservaaula.test"])
    clave: str = Field(min_length=1, examples=["Estudiante123*"])


class Espacio(BaseModel):
    model_config = ConfigDict(validate_default=True)
    nombre: Any = Field(None, examples=["Sala 202"])
    tipo: Any = Field(None, examples=["Sala"])
    capacidad: Any = Field(None, examples=[30])
    ubicacion: Any = Field(None, examples=["Bloque A, piso 2"])

    @field_validator("nombre")
    def validar_nombre(cls, v):
        return _texto(v, 3, 80)

    @field_validator("tipo")
    def validar_tipo(cls, v):
        if v not in TIPOS:
            raise ValueError("Debe ser uno de: " + ", ".join(TIPOS))
        return v

    @field_validator("capacidad")
    def validar_capacidad(cls, v):
        return _entero(v, 500, "Debe ser un entero entre 1 y 500")

    @field_validator("ubicacion")
    def validar_ubicacion(cls, v):
        return _texto(v, 3, 120)


class Reserva(BaseModel):
    model_config = ConfigDict(validate_default=True)
    espacio_id: Any = Field(None, examples=[1])
    motivo: Any = Field(None, examples=["Tutoría de programación"])
    fecha: Any = Field(None, examples=["2027-03-15"])
    hora_inicio: Any = Field(None, examples=["08:00"])
    hora_fin: Any = Field(None, examples=["10:00"])
    asistentes: Any = Field(None, examples=[15])

    @field_validator("espacio_id")
    def validar_espacio(cls, v):
        return _entero(v, MAX_ID, "Selecciona un espacio")

    @field_validator("motivo")
    def validar_motivo(cls, v):
        return _texto(v, 5, 150)

    @field_validator("fecha")
    def validar_fecha(cls, v):
        try:
            fecha = datetime.strptime(v, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            raise ValueError("Debe tener el formato AAAA-MM-DD") from None
        if fecha < hoy_colombia():
            raise ValueError("No puede ser una fecha pasada")
        return fecha

    @field_validator("hora_inicio", "hora_fin")
    def validar_hora(cls, v, info):
        if not isinstance(v, str) or not HORA.fullmatch(v):
            raise ValueError("Debe tener el formato HH:MM")
        # si la reserva es para hoy, la hora de inicio no puede haber pasado
        if info.field_name == "hora_inicio":
            ahora = ahora_colombia()
            if info.data.get("fecha") == ahora.date() and v < ahora.strftime("%H:%M"):
                raise ValueError("Esa hora ya pasó")
        if info.field_name == "hora_fin" and v <= info.data.get("hora_inicio", ""):
            raise ValueError("Debe ser posterior a la hora de inicio")
        return v

    @field_validator("asistentes")
    def validar_asistentes(cls, v):
        return _entero(v, 500, "Debe ser un entero entre 1 y 500")
