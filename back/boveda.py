"""
back/boveda.py

Esta clase es la encargada de coordinar todo lo demas: usa
cripto.py para cifrar/descifrar, y archivo_boveda.py para leer y
escribir el archivo en disco. Tambien guarda las credenciales en memoria
mientras el programa esta abierto, y tiene los metodos para hacer el
CRUD (agregar, listar, editar, eliminar credenciales).
"""

import json
import os
from . import cripto
from .cripto import ParametrosArgon2, ErrorDescifrado
from .archivo_boveda import ArchivoBoveda, leer_archivo_boveda, escribir_archivo_boveda
from .models import Credencial, fecha_actual


class ErrorContrasenaIncorrecta(Exception):
    """La contraseña maestra ingresada no es correcta, o el archivo
    info.enc fue modificado por alguien mas."""


class Boveda:
    def __init__(self, ruta):
        self.ruta = ruta
        self.key = None
        self.salt = None
        self.parametros = None
        self.credenciales = {}

    def existe(self):
        return os.path.isfile(self.ruta)

    def esta_desbloqueada(self):
        return self.key is not None

    # ------------------------------------------------------------------
    # Creacion / apertura de la boveda
    # ------------------------------------------------------------------

    def crear(self, contrasena_maestra):
        """Crea una boveda nueva y vacia, la cifra y la guarda en disco."""
        self.salt = cripto.generar_salt()
        self.parametros = ParametrosArgon2()  # valores por defecto
        self.key = cripto.derivar_key(contrasena_maestra, self.salt, self.parametros)
        self.credenciales = {}
        self.guardar()

    def desbloquear(self, contrasena_maestra):
        """Abre una boveda que ya existe. Si la contraseña esta mal, o si
        el archivo fue modificado, lanza ErrorContrasenaIncorrecta."""
        archivo = leer_archivo_boveda(self.ruta)
        self.salt = archivo.salt
        self.parametros = archivo.parametros

        key = cripto.derivar_key(contrasena_maestra, self.salt, self.parametros)

        try:
            texto_plano = cripto.descifrar(
                key, archivo.nonce, archivo.texto_cifrado, archivo.etiqueta
            )
        except ErrorDescifrado as error:
            raise ErrorContrasenaIncorrecta(str(error))

        self.key = key
        datos = json.loads(texto_plano.decode("utf-8"))
        self.credenciales = {
            item["id"]: Credencial.desde_diccionario(item) for item in datos.get("credenciales", [])
        }

    def bloquear(self):
        """Borra de la memoria la llave y las credenciales, para que no
        queden datos sensibles disponibles despues de cerrar sesion."""
        self.key = None
        self.credenciales = {}

    # ------------------------------------------------------------------
    # Guardado
    # ------------------------------------------------------------------

    def guardar(self):
        """Cifra las credenciales actuales y sobrescribe el archivo
        info.enc (con un nonce nuevo cada vez, pero la misma sal de
        siempre)."""
        if self.key is None or self.salt is None or self.parametros is None:
            raise RuntimeError("La boveda no esta desbloqueada.")

        contenido = {"credenciales": [c.a_diccionario() for c in self.credenciales.values()]}
        texto_plano = json.dumps(contenido, ensure_ascii=False).encode("utf-8")

        nonce, texto_cifrado, etiqueta = cripto.cifrar(self.key, texto_plano)

        archivo = ArchivoBoveda(
            salt=self.salt,
            parametros=self.parametros,
            nonce=nonce,
            etiqueta=etiqueta,
            texto_cifrado=texto_cifrado,
        )

        carpeta = os.path.dirname(self.ruta)
        if carpeta:
            os.makedirs(carpeta, exist_ok=True)
        escribir_archivo_boveda(self.ruta, archivo)

    # ------------------------------------------------------------------
    # Operaciones CRUD
    # ------------------------------------------------------------------

    def listar_credenciales(self):
        return sorted(self.credenciales.values(), key=lambda c: c.sitio.lower())

    def obtener_credencial(self, id_credencial):
        return self.credenciales[id_credencial]

    def buscar_credenciales(self, texto):
        """Busca credenciales cuyo sitio o usuario contengan `texto`
        (sin importar mayusculas/minusculas). Devuelve una lista
        ordenada por sitio, igual que listar_credenciales()."""
        texto = texto.strip().lower()
        if not texto:
            return self.listar_credenciales()
        return [
            credencial
            for credencial in self.listar_credenciales()
            if texto in credencial.sitio.lower() or texto in credencial.usuario.lower()
        ]

    def agregar_credencial(self, sitio, usuario, contrasena, notas=""):
        credencial = Credencial(sitio=sitio, usuario=usuario, contrasena=contrasena, notas=notas)
        self.credenciales[credencial.id] = credencial
        return credencial

    def actualizar_credencial(self, id_credencial, sitio, usuario, contrasena, notas=""):
        credencial = self.credenciales[id_credencial]
        credencial.sitio = sitio
        credencial.usuario = usuario
        credencial.contrasena = contrasena
        credencial.notas = notas
        credencial.fecha_actualizacion = fecha_actual()
        return credencial

    def eliminar_credencial(self, id_credencial):
        del self.credenciales[id_credencial]
