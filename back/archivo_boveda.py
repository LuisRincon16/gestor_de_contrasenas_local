"""
back/archivo_boveda.py

Este archivo se encarga de convertir la informacion de la boveda en bytes
para guardarla en disco, y de hacer el proceso contrario: leer esos bytes
y separarlos de nuevo en sus partes. No sabe nada de contraseñas ni de
las credenciales en si, solo arma y desarma el archivo info.enc.

El archivo info.enc queda organizado asi, en este orden:

    encabezado (b"PMV1")   -> 4 bytes
    salt                    -> 16 bytes
    costo_tiempo            -> 4 bytes
    costo_memoria           -> 4 bytes
    paralelismo             -> 1 byte
    nonce                   -> 12 bytes
    etiqueta                -> 16 bytes
    texto_cifrado           -> el resto del archivo

El "encabezado" sirve para poder detectar rapido si el archivo no tiene
el formato esperado (por ejemplo si esta dañado), antes de intentar
descifrar nada.
"""

import struct

from .cripto import ParametrosArgon2, LONGITUD_SALT, LONGITUD_NONCE, LONGITUD_ETIQUETA

ENCABEZADO = b"PMV1"

# Tamaño de la parte fija del archivo (todo menos el texto cifrado, que
# puede tener cualquier longitud dependiendo de cuantas credenciales haya).
TAMANO_ENCABEZADO = 4 + LONGITUD_SALT + 4 + 4 + 1


class ErrorArchivoInvalido(Exception):
    """Se lanza cuando el archivo info.enc no tiene el formato esperado
    o esta incompleto/dañado."""


class ArchivoBoveda:
    def __init__(self, salt, parametros, nonce, etiqueta, texto_cifrado):
        self.salt = salt
        self.parametros = parametros
        self.nonce = nonce
        self.etiqueta = etiqueta
        self.texto_cifrado = texto_cifrado

    def a_bytes(self):
        """Junta toda la informacion en una sola secuencia de bytes,
        lista para guardar en el archivo."""
        datos = ENCABEZADO
        datos += self.salt
        datos += struct.pack(">I", self.parametros.costo_tiempo)
        datos += struct.pack(">I", self.parametros.costo_memoria)
        datos += struct.pack(">B", self.parametros.paralelismo)
        datos += self.nonce
        datos += self.etiqueta
        datos += self.texto_cifrado
        return datos

    @classmethod
    def desde_bytes(cls, datos):
        """Toma los bytes leidos del archivo y los separa en sus partes,
        en el mismo orden en que fueron guardados."""
        if len(datos) < TAMANO_ENCABEZADO + LONGITUD_NONCE + LONGITUD_ETIQUETA:
            raise ErrorArchivoInvalido("El archivo info.enc esta incompleto o dañado.")

        posicion = 0

        encabezado = datos[posicion:posicion + 4]
        posicion += 4
        if encabezado != ENCABEZADO:
            raise ErrorArchivoInvalido("El archivo no tiene el formato esperado.")

        salt = datos[posicion:posicion + LONGITUD_SALT]
        posicion += LONGITUD_SALT

        costo_tiempo = struct.unpack(">I", datos[posicion:posicion + 4])[0]
        posicion += 4

        costo_memoria = struct.unpack(">I", datos[posicion:posicion + 4])[0]
        posicion += 4

        paralelismo = struct.unpack(">B", datos[posicion:posicion + 1])[0]
        posicion += 1

        nonce = datos[posicion:posicion + LONGITUD_NONCE]
        posicion += LONGITUD_NONCE

        etiqueta = datos[posicion:posicion + LONGITUD_ETIQUETA]
        posicion += LONGITUD_ETIQUETA

        texto_cifrado = datos[posicion:]

        parametros = ParametrosArgon2(
            costo_tiempo=costo_tiempo,
            costo_memoria=costo_memoria,
            paralelismo=paralelismo,
        )

        return cls(salt, parametros, nonce, etiqueta, texto_cifrado)


def leer_archivo_boveda(ruta):
    with open(ruta, "rb") as f:
        datos = f.read()
    return ArchivoBoveda.desde_bytes(datos)

def escribir_archivo_boveda(ruta, archivo_boveda):
    with open(ruta, "wb") as f:
        f.write(archivo_boveda.a_bytes())
