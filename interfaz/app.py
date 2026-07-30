"""
interfaz/aplicacion.py

Ventana principal del programa. Decide que pantalla mostrar (crear
boveda, iniciar sesion, o la vista principal con las credenciales) y
guarda la referencia a la boveda mientras dura el programa abierto.
"""

import os
import tkinter as tk
from tkinter import messagebox

from back.boveda import Boveda
from .view_inicio import VistaInicio
from .view_boveda import VistaBoveda
from .estilos import aplicar_estilos, COLORES

# Se calcula la carpeta raiz del proyecto subiendo dos niveles desde este
# archivo (interfaz/aplicacion.py -> interfaz -> raiz del proyecto). Asi
# la ruta al archivo info.enc funciona sin importar desde donde se
# ejecute el programa.
_CARPETA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_DATOS = os.path.join(_CARPETA_RAIZ, "datos")
RUTA_BOVEDA = os.path.join(CARPETA_DATOS, "info.enc")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestor de Contraseñas Local")
        self.geometry("860x570")
        self.minsize(720, 480)

        aplicar_estilos(self)
        self.configure(bg=COLORES["fondo"])
        self._centrar_ventana()

        self.boveda = Boveda(RUTA_BOVEDA)

        self._pantalla_actual = None
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)

        self.mostrar_inicio()

    # ------------------------------------------------------------------

    def _centrar_ventana(self):
        self.update_idletasks()
        ancho, alto = 860, 570
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _mostrar_pantalla(self, pantalla):
        if self._pantalla_actual is not None:
            self._pantalla_actual.destroy()
        self._pantalla_actual = pantalla
        pantalla.pack(fill="both", expand=True)

    def mostrar_inicio(self):
        creando = not self.boveda.existe()
        pantalla = VistaInicio(self, creando=creando, al_ingresar=self.mostrar_boveda)
        self._mostrar_pantalla(pantalla)

    def mostrar_boveda(self):
        pantalla = VistaBoveda(self, self.boveda)
        self._mostrar_pantalla(pantalla)

    # ------------------------------------------------------------------

    def _al_cerrar(self):
        if self.boveda.esta_desbloqueada():
            try:
                self.boveda.guardar()
            except Exception as error:
                messagebox.showerror(
                    "Error al guardar",
                    f"No se pudieron guardar los cambios antes de cerrar:\n{error}",
                )
                if not messagebox.askyesno("Cerrar de todas formas", "¿Cerrar sin guardar?"):
                    return
            self.boveda.bloquear()
        self.destroy()