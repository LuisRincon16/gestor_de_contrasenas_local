"""
back/generador_contrasenas.py

Genera contraseñas seguras usando el modulo `secrets`, que usa el
generador aleatorio seguro del sistema operativo. No se debe usar el
modulo `random` para esto, porque no es seguro para fines criptograficos
(su algoritmo es predecible si alguien conoce suficientes valores).
"""

import secrets
import string

# Conjunto de simbolos por defecto cuando no se pasa uno personalizado.
SIMBOLOS_POR_DEFECTO = "!@#$%^&*()-_=+[]{}?"


def generar_contrasena(
    longitud=24,
    usar_mayusculas=True,
    usar_minusculas=True,
    usar_numeros=True,
    usar_simbolos=True,
    longitud_minima=8,
    caracteres_personalizados=None,
):
    """Genera una contraseña aleatoria segura con secrets.choice.

    Parametros:
        longitud: cantidad de caracteres de la contraseña (por defecto 24).
        usar_mayusculas / usar_minusculas / usar_numeros / usar_simbolos:
            activan o desactivan cada tipo de caracter por defecto.
        longitud_minima: longitud mas corta permitida (por defecto 8).
            Si `longitud` es menor a este valor, se lanza ValueError.
        caracteres_personalizados: si se pasa un string (por ejemplo
            "ABCDEF123456"), se usa exactamente ese conjunto de
            caracteres en vez de armar los grupos con las banderas
            usar_mayusculas/usar_minusculas/usar_numeros/usar_simbolos.
            Permite configurar libremente el alfabeto de la contraseña.

    Devuelve la contraseña generada (str).
    """
    if longitud < longitud_minima:
        raise ValueError(f"La longitud minima permitida es {longitud_minima}.")

    if caracteres_personalizados is not None:
        # Conjunto de caracteres configurable: el usuario decide
        # exactamente que caracteres se pueden usar.
        if len(caracteres_personalizados) == 0:
            raise ValueError("El conjunto de caracteres personalizado no puede estar vacío.")
        todos_los_caracteres = caracteres_personalizados
        return "".join(secrets.choice(todos_los_caracteres) for _ in range(longitud))

    grupos = []
    if usar_mayusculas:
        grupos.append(string.ascii_uppercase)
    if usar_minusculas:
        grupos.append(string.ascii_lowercase)
    if usar_numeros:
        grupos.append(string.digits)
    if usar_simbolos:
        grupos.append(SIMBOLOS_POR_DEFECTO)

    if not grupos:
        raise ValueError("Debes seleccionar al menos un tipo de caracter.")

    todos_los_caracteres = "".join(grupos)

    # Se asegura que la contraseña tenga al menos un caracter de cada tipo
    # elegido, y el resto de la longitud se completa de forma aleatoria
    # usando secrets.choice (generador criptograficamente seguro).
    caracteres_contrasena = [secrets.choice(grupo) for grupo in grupos]
    faltantes = longitud - len(caracteres_contrasena)
    caracteres_contrasena += [secrets.choice(todos_los_caracteres) for _ in range(faltantes)]

    # Se revuelve el orden para que no siempre empiece con el mismo tipo
    # de caracter (por ejemplo, siempre una mayuscula de primeras). Se usa
    # secrets.SystemRandom en vez de random.shuffle por el mismo motivo
    # de seguridad explicado arriba.
    secrets.SystemRandom().shuffle(caracteres_contrasena)

    return "".join(caracteres_contrasena)
