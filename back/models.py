"""
back/modelos.py

Modelo de datos que representa una credencial guardada en la boveda.
"""

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone


def fecha_actual():
    return datetime.now(timezone.utc).isoformat()

@dataclass
class Credencial:
    sitio: str
    usuario: str
    contrasena: str
    notas: str = ""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    fecha_creacion: str = field(default_factory=fecha_actual)
    fecha_actualizacion: str = field(default_factory=fecha_actual)

    def a_diccionario(self):
        return asdict(self)

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            id=datos["id"],
            sitio=datos["sitio"],
            usuario=datos["usuario"],
            contrasena=datos["contrasena"],
            notas=datos.get("notas", ""),
            fecha_creacion=datos.get("fecha_creacion", fecha_actual()),
            fecha_actualizacion=datos.get("fecha_actualizacion", fecha_actual()),
        )
