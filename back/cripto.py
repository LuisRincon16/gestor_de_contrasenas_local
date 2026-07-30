"""
nucleo/criptografia.py

Este archivo contiene todo lo relacionado con la parte criptografica del
gestor de contraseñas:

- Derivar una llave a partir de la contraseña maestra usando Argon2id.
- Cifrar y descifrar el contenido de la boveda usando AES-GCM.

Los demas archivos del proyecto no deben hacer operaciones criptograficas
por su cuenta, siempre deben usar las funciones que estan aqui.
"""

import os
from dataclasses import dataclass

from argon2.low_level import hash_secret_raw, Type
from Crypto.Cipher import AES


# Tamaño de la llave que se genera: 32 bytes (256 bits), para usar con AES-256.
LONGITUD_LLAVE = 32

# Tamaño de la salt que se usa para Argon2id.
LONGITUD_SALT = 16

# Tamaño del nonce que usa AES-GCM. Se recomienda que sea de 12 bytes (96 bits).
LONGITUD_NONCE = 12

# Tamaño de la etiqueta (tag) de autenticacion que genera AES-GCM.
LONGITUD_ETIQUETA = 16

# Parametros de costo por defecto para Argon2id. Se buscan valores que den
# un buen nivel de seguridad sin que el usuario tenga que esperar demasiado
# al iniciar sesion.
COSTO_TIEMPO_DEFECTO = 3        # numero de iteraciones
COSTO_MEMORIA_DEFECTO = 65536   # memoria en KiB (64 MB)
PARALELISMO_DEFECTO = 4         # hilos en paralelo


@dataclass
class ParametrosArgon2:
    """Guarda los parametros de costo usados para derivar la llave con
    Argon2id. Estos valores no son secretos: se guardan junto con la sal
    dentro del archivo info.enc, porque se necesitan para volver a
    calcular la misma llave con la misma contraseña maestra."""
    costo_tiempo: int = COSTO_TIEMPO_DEFECTO
    costo_memoria: int = COSTO_MEMORIA_DEFECTO
    paralelismo: int = PARALELISMO_DEFECTO


class ErrorDescifrado(Exception):
    """Se lanza cuando no se pudo descifrar la informacion: la contraseña
    es incorrecta o el archivo fue modificado por alguien mas."""


def generar_salt():
    """Genera una salt aleatoria usando un generador aleatorio seguro (CSPRNG)."""
    return os.urandom(LONGITUD_SALT)


def derivar_key(contrasena, salt, parametros):
    """Genera una llave de 32 bytes a partir de la contraseña maestra
    usando Argon2id. Con la misma contraseña, la misma sal y los mismos
    parametros, siempre se obtiene exactamente la misma llave."""
    return hash_secret_raw(
        secret=contrasena.encode("utf-8"),
        salt=salt,
        time_cost=parametros.costo_tiempo,
        memory_cost=parametros.costo_memoria,
        parallelism=parametros.paralelismo,
        hash_len=LONGITUD_LLAVE,
        type=Type.ID,  # Argon2id: la variante recomendada actualmente,
                       # resistente a ataques con GPU/ASIC gracias al
                       # costo de memoria configurable.
    )


def cifrar(llave, texto_plano):
    """Cifra los bytes de texto_plano usando AES-256-GCM.
    Devuelve una tupla (nonce, texto_cifrado, etiqueta).
    El nonce se genera de nuevo cada vez que se cifra algo, nunca se
    reutiliza."""
    nonce = os.urandom(LONGITUD_NONCE)
    cifrador = AES.new(llave, AES.MODE_GCM, nonce=nonce)
    texto_cifrado, etiqueta = cifrador.encrypt_and_digest(texto_plano)
    return nonce, texto_cifrado, etiqueta


def descifrar(key, nonce, texto_cifrado, etiqueta):
    """Descifra y verifica la autenticidad de la informacion usando
    AES-256-GCM. Si la contraseña es incorrecta o el archivo fue
    modificado, la verificacion falla y se lanza ErrorDescifrado."""
    cifrador = AES.new(key, AES.MODE_GCM, nonce=nonce)
    try:
        return cifrador.decrypt_and_verify(texto_cifrado, etiqueta)
    except ValueError:
        raise ErrorDescifrado(
            "No se pudo descifrar la boveda: la contraseña es incorrecta "
            "o el archivo fue modificado."
        )
