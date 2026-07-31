"""
interfaz/aplicacion.py

Ventana principal del programa. Decide que pantalla mostrar (crear
boveda, iniciar sesion, o la vista principal con las credenciales) y
guarda la referencia a la boveda mientras dura el programa abierto.
"""

import ctypes
import json
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

from back.boveda import Boveda
from .view_inicio import VistaInicio
from .view_boveda import VistaBoveda
from .estilos import aplicar_estilos, establecer_modo, modo_oscuro_activo, COLORES

# Se calcula la carpeta raiz del proyecto subiendo dos niveles desde este
# archivo (interfaz/aplicacion.py -> interfaz -> raiz del proyecto). Asi
# la ruta al archivo info.enc funciona sin importar desde donde se
# ejecute el programa.
_CARPETA_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_DATOS = os.path.join(_CARPETA_RAIZ, "datos")
RUTA_BOVEDA = os.path.join(CARPETA_DATOS, "info.enc")
RUTA_PREFERENCIAS = os.path.join(CARPETA_DATOS, "preferencias.json")

# Minutos de inactividad (sin mover el mouse ni tocar el teclado) antes
# de bloquear automaticamente la boveda. Cambia este numero si quieres
# otro tiempo de espera.
MINUTOS_INACTIVIDAD = 5
MS_INACTIVIDAD = MINUTOS_INACTIVIDAD * 60 * 1000
ANCHO_VENTANA = 990
ALTO_VENTANA = 800
MIN_ANCHO_VENTANA = 860
MIN_ALTO_VENTANA = 570


def habilitar_dpi_alto_en_windows():
    """Marca el proceso como DPI-aware antes de crear la ventana Tk."""
    if not sys.platform.startswith("win"):
        return

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except Exception:
        pass

    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestor de Contraseñas Local")
        self.geometry(f"{ANCHO_VENTANA}x{ALTO_VENTANA}")
        self.minsize(MIN_ANCHO_VENTANA, MIN_ALTO_VENTANA)

        establecer_modo(self._cargar_modo_guardado())
        aplicar_estilos(self)
        self.configure(bg=COLORES["fondo"])
        self._centrar_ventana()

        self.boveda = Boveda(RUTA_BOVEDA)

        self._pantalla_actual = None
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)

        # Barra superior fija, por fuera de las pantallas (que se destruyen
        # y recrean al navegar). Reserva su propio espacio en vez de
        # "flotar" encima del contenido, para que nunca choque con los
        # botones o titulos de cada pantalla (login o boveda).
        self.barra_tema = tk.Frame(self, bg=COLORES["fondo"])
        self.barra_tema.pack(side="top", fill="x")
        self.boton_tema = ttk.Button(
            self.barra_tema, style="Tema.TButton", command=self._alternar_tema
        )
        self._actualizar_texto_boton_tema()
        self.boton_tema.pack(side="left", padx=14, pady=10)

        # Auto-bloqueo por inactividad: cualquier movimiento de mouse,
        # tecla o clic reinicia el contador. Si pasan MS_INACTIVIDAD sin
        # actividad y la boveda esta desbloqueada, se bloquea sola.
        self._temporizador_bloqueo = None
        self.bind_all("<Motion>", self._reiniciar_temporizador_inactividad)
        self.bind_all("<Key>", self._reiniciar_temporizador_inactividad)
        self.bind_all("<Button>", self._reiniciar_temporizador_inactividad)

        self.mostrar_inicio()

    # ------------------------------------------------------------------

    def _centrar_ventana(self):
        self.update_idletasks()
        ancho, alto = ANCHO_VENTANA, ALTO_VENTANA
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _mostrar_pantalla(self, pantalla):
        if self._pantalla_actual is not None:
            self._pantalla_actual.destroy()
        self._pantalla_actual = pantalla
        pantalla.pack(fill="both", expand=True)

    def mostrar_inicio(self):
        # Ya no hay sesion abierta: no tiene sentido seguir contando
        # inactividad hasta que alguien vuelva a desbloquear la boveda.
        self._cancelar_temporizador_inactividad()
        creando = not self.boveda.existe()
        pantalla = VistaInicio(self, creando=creando, al_ingresar=self.mostrar_boveda)
        self._mostrar_pantalla(pantalla)

    def mostrar_boveda(self):
        pantalla = VistaBoveda(self, self.boveda)
        self._mostrar_pantalla(pantalla)
        self._reiniciar_temporizador_inactividad()

    # ------------------------------------------------------------------
    # Modo claro / oscuro
    # ------------------------------------------------------------------

    def _actualizar_texto_boton_tema(self):
        self.boton_tema.config(text="☀️ Modo claro" if modo_oscuro_activo() else "🌙 Modo oscuro")

    def _alternar_tema(self):
        establecer_modo(not modo_oscuro_activo())
        aplicar_estilos(self)
        self._guardar_modo_guardado()
        self.configure(bg=COLORES["fondo"])
        self.barra_tema.configure(bg=COLORES["fondo"])
        self._actualizar_texto_boton_tema()
        # Los tk.Frame de las pantallas fijan su color de fondo una sola
        # vez al crearse (bg=COLORES["fondo"/"tarjeta"]), asi que la forma
        # mas simple y segura de que tomen la paleta nueva es reconstruir
        # la pantalla que este activa en este momento.
        if self.boveda.esta_desbloqueada():
            self.mostrar_boveda()
        else:
            self.mostrar_inicio()

    # ------------------------------------------------------------------
    # Auto-bloqueo por inactividad
    # ------------------------------------------------------------------

    def _cancelar_temporizador_inactividad(self):
        if self._temporizador_bloqueo is not None:
            self.after_cancel(self._temporizador_bloqueo)
            self._temporizador_bloqueo = None

    def _reiniciar_temporizador_inactividad(self, evento=None):
        self._cancelar_temporizador_inactividad()
        if self.boveda.esta_desbloqueada():
            self._temporizador_bloqueo = self.after(MS_INACTIVIDAD, self._bloquear_por_inactividad)

    def _bloquear_por_inactividad(self):
        self._temporizador_bloqueo = None
        if not self.boveda.esta_desbloqueada():
            return
        try:
            self.boveda.guardar()
        except Exception as error:
            messagebox.showerror(
                "Error al guardar",
                f"No se pudieron guardar los cambios antes del bloqueo automatico:\n{error}",
            )
        self.boveda.bloquear()
        self.mostrar_inicio()
        messagebox.showinfo(
            "Sesión bloqueada",
            f"La sesión se bloqueó automáticamente tras {MINUTOS_INACTIVIDAD} minutos de inactividad.",
        )

    # ------------------------------------------------------------------
    # Preferencias locales
    # ------------------------------------------------------------------

    def _cargar_modo_guardado(self):
        try:
            with open(RUTA_PREFERENCIAS, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (FileNotFoundError, OSError, json.JSONDecodeError):
            return False

        return datos.get("modo") == "oscuro"

    def _guardar_modo_guardado(self):
        try:
            os.makedirs(CARPETA_DATOS, exist_ok=True)
            with open(RUTA_PREFERENCIAS, "w", encoding="utf-8") as archivo:
                json.dump(
                    {"modo": "oscuro" if modo_oscuro_activo() else "claro"},
                    archivo,
                    ensure_ascii=False,
                    indent=2,
                )
        except OSError as error:
            messagebox.showwarning("Preferencia no guardada", f"No se pudo guardar el modo visual:\n{error}")

    # ------------------------------------------------------------------

    def _al_cerrar(self):
        self._guardar_modo_guardado()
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