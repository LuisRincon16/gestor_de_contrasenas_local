"""
back/generador_contrasenas.py

Genera contraseñas seguras usando el modulo `secrets`, que usa el
generador aleatorio seguro del sistema operativo. No se debe usar el
modulo `random` para esto, porque no es seguro para fines criptograficos
(su algoritmo es predecible si alguien conoce suficientes valores).
"""

import secrets
import string

def generar_contrasena(longitud=16, usar_mayusculas=True, usar_minusculas=True,
                        usar_numeros=True, usar_simbolos=True):
    if longitud < 4:
        raise ValueError("La longitud minima recomendada es 4.")

    grupos = []
    if usar_mayusculas:
        grupos.append(string.ascii_uppercase)
    if usar_minusculas:
        grupos.append(string.ascii_lowercase)
    if usar_numeros:
        grupos.append(string.digits)
    if usar_simbolos:
        grupos.append("!@#$%^&*()-_=+[]{}?")

    if not grupos:
        raise ValueError("Debes seleccionar al menos un tipo de caracter.")

    todos_los_caracteres = "".join(grupos)

    # Se asegura que la contraseña tenga al menos un caracter de cada tipo
    # elegido, y el resto de la longitud se completa de forma aleatoria.
    caracteres_contrasena = [secrets.choice(grupo) for grupo in grupos]
    faltantes = longitud - len(caracteres_contrasena)
    caracteres_contrasena += [secrets.choice(todos_los_caracteres) for _ in range(faltantes)]

    # Se revuelve el orden para que no siempre empiece con el mismo tipo
    # de caracter (por ejemplo, siempre una mayuscula de primeras).
    secrets.SystemRandom().shuffle(caracteres_contrasena)

    return "".join(caracteres_contrasena)
