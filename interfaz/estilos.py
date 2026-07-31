"""
interfaz/estilos.py

Define los colores, fuentes y estilos ttk que usan todas las pantallas
de la interfaz, para que la apariencia sea moderna y consistente en
toda la aplicacion. No contiene logica del programa, solo apariencia.

Soporta modo claro y modo oscuro: COLORES es un diccionario que se
puede "mutar" con establecer_modo(oscuro=True/False), y despues hay
que volver a llamar aplicar_estilos(ventana) para que los estilos ttk
tomen los colores nuevos.
"""

from tkinter import ttk

PALETA_CLARA = {
    "fondo": "#F3F4F6",
    "tarjeta": "#FFFFFF",
    "primario": "#4F46E5",
    "primario_oscuro": "#4338CA",
    "primario_claro": "#EEF2FF",
    "peligro": "#DC2626",
    "peligro_oscuro": "#B91C1C",
    "exito": "#059669",
    "texto": "#111827",
    "texto_secundario": "#6B7280",
    "borde": "#E5E7EB",
    "blanco": "#FFFFFF",
    "scroll_fondo": "#ECECEC",
    "scroll_boton": "#5B4CF0",
    "entry_fondo": "#FFFFFF",
    "entry_borde": "#BFC5D2",
}

PALETA_OSCURA = {
    "fondo": "#111827",
    "tarjeta": "#1F2937",
    "primario": "#6366F1",
    "primario_oscuro": "#818CF8",
    "primario_claro": "#312E81",
    "peligro": "#F87171",
    "peligro_oscuro": "#FCA5A5",
    "exito": "#34D399",
    "texto": "#F3F4F6",
    "texto_secundario": "#9CA3AF",
    "borde": "#374151",
    "blanco": "#FFFFFF",
    "scroll_fondo": "#1F2937",
    "scroll_boton": "#6366F1",
    "entry_fondo": "#1F2937",
    "entry_borde": "#3B4A63", 
}

FUENTE = "Segoe UI"

# COLORES se muta en el lugar (no se reasigna) para que los modulos que
# hicieron "from .estilos import COLORES" sigan viendo los valores
# actualizados despues de cambiar de modo.
COLORES = dict(PALETA_CLARA)
_modo_actual = "claro"
_DPI_BASE = 96.0


def _obtener_escala_interfaz(ventana):
    try:
        dpi = float(ventana.winfo_fpixels("1i"))
    except Exception:
        return 1.0

    if dpi <= 0:
        return 1.0

    return max(1.0, dpi / _DPI_BASE)


def _escalar_tupla(valores, escala):
    return tuple(max(1, round(valor * escala)) for valor in valores)


def modo_oscuro_activo():
    return _modo_actual == "oscuro"


def establecer_modo(oscuro):
    """Cambia la paleta activa. Hay que llamar aplicar_estilos(ventana)
    despues de esto para que los estilos ttk se actualicen, y volver a
    construir la pantalla actual para que los tk.Frame con bg fijo
    tomen los colores nuevos."""
    global _modo_actual
    _modo_actual = "oscuro" if oscuro else "claro"
    COLORES.clear()
    COLORES.update(PALETA_OSCURA if oscuro else PALETA_CLARA)


def aplicar_estilos(ventana):
    """Configura el tema ttk y todos los estilos personalizados. Se
    puede llamar varias veces (por ejemplo al alternar modo oscuro)
    para volver a generar los estilos con los colores actuales de
    COLORES."""
    ventana.configure(bg=COLORES["fondo"])

    escala = _obtener_escala_interfaz(ventana)
    ventana.tk.call("tk", "scaling", (96.0 * escala) / 72.0)

    estilo = ttk.Style(ventana)
    # "clam" es el tema que mejor permite personalizar colores de
    # botones, bordes y encabezados de tabla en todas las plataformas.
    estilo.theme_use("clam")

    # ---- Contenedores ----------------------------------------------------
    estilo.configure("Fondo.TFrame", background=COLORES["fondo"])
    estilo.configure("Tarjeta.TFrame", background=COLORES["tarjeta"])

    # ---- Etiquetas ---------------------------------------------------------
    estilo.configure("TLabel", background=COLORES["fondo"], foreground=COLORES["texto"], font=(FUENTE, 10))
    estilo.configure("Tarjeta.TLabel", background=COLORES["tarjeta"], foreground=COLORES["texto"], font=(FUENTE, 10))
    estilo.configure("Titulo.TLabel", background=COLORES["fondo"], foreground=COLORES["texto"], font=(FUENTE, 20, "bold"))
    estilo.configure("TituloTarjeta.TLabel", background=COLORES["tarjeta"], foreground=COLORES["texto"], font=(FUENTE, 20, "bold"))
    estilo.configure("Subtitulo.TLabel", background=COLORES["tarjeta"], foreground=COLORES["texto_secundario"], font=(FUENTE, 10), justify="center")
    estilo.configure("CampoTitulo.TLabel", background=COLORES["tarjeta"], foreground=COLORES["texto"], font=(FUENTE, 9, "bold"))

    # ---- Botones -------------------------------------------------------------
    estilo.configure("Primario.TButton", background=COLORES["primario"], foreground=COLORES["blanco"],
                      font=(FUENTE, 10, "bold"), padding=_escalar_tupla((16, 10), escala), borderwidth=0, focusthickness=0)
    estilo.map("Primario.TButton",
               background=[("active", COLORES["primario_oscuro"]), ("pressed", COLORES["primario_oscuro"])])

    estilo.configure("Secundario.TButton", background=COLORES["tarjeta"], foreground=COLORES["primario"],
                      font=(FUENTE, 10, "bold"), padding=_escalar_tupla((14, 9), escala), borderwidth=1, relief="solid", focusthickness=0)
    estilo.map("Secundario.TButton",
               background=[("active", COLORES["primario_claro"])],
               bordercolor=[("!disabled", COLORES["primario"])])

    estilo.configure("Peligro.TButton", background=COLORES["peligro"], foreground=COLORES["blanco"],
                      font=(FUENTE, 10, "bold"), padding=_escalar_tupla((14, 9), escala), borderwidth=0, focusthickness=0)
    estilo.map("Peligro.TButton",
               background=[("active", COLORES["peligro_oscuro"]), ("pressed", COLORES["peligro_oscuro"])])

    estilo.configure("Texto.TButton", background=COLORES["fondo"], foreground=COLORES["texto_secundario"],
                      font=(FUENTE, 9, "bold"), padding=_escalar_tupla((10, 8), escala), borderwidth=0, focusthickness=0)
    estilo.map("Texto.TButton", foreground=[("active", COLORES["primario"])])

    # ---- Boton flotante de alternar tema (esquina) --------------------------
    estilo.configure("Tema.TButton", background=COLORES["fondo"], foreground=COLORES["texto"],
                      font=(FUENTE, 9, "bold"), padding=_escalar_tupla((10, 6), escala), borderwidth=1, relief="solid",
                      focusthickness=0)
    estilo.map("Tema.TButton",
               background=[("active", COLORES["primario_claro"])],
               bordercolor=[("!disabled", COLORES["borde"])])

    # ---- Campos de entrada -------------------------------------------------------
    color_campo = COLORES["tarjeta"] if modo_oscuro_activo() else COLORES["blanco"]
    estilo.configure("TEntry", fieldbackground=color_campo, foreground=COLORES["texto"],
                      bordercolor=COLORES["borde"], lightcolor=COLORES["borde"], darkcolor=COLORES["borde"],
                      borderwidth=1, padding=_escalar_tupla((8, 8), escala), font=(FUENTE, 10), insertcolor=COLORES["texto"])
    estilo.map("TEntry", bordercolor=[("focus", COLORES["primario"])])

    estilo.configure("TSpinbox", fieldbackground=color_campo, foreground=COLORES["texto"],
                      padding=_escalar_tupla((6, 6), escala), font=(FUENTE, 10))

    estilo.configure("TCheckbutton", background=COLORES["tarjeta"], foreground=COLORES["texto"], font=(FUENTE, 10))
    estilo.map("TCheckbutton", background=[("active", COLORES["tarjeta"])])

    # ---- Tabla de credenciales --------------------------------------------------
    estilo.configure("Boveda.Treeview", background=COLORES["tarjeta"], fieldbackground=COLORES["tarjeta"],
                      foreground=COLORES["texto"], rowheight=max(28, round(34 * escala)), borderwidth=0, font=(FUENTE, 10))
    estilo.configure("Boveda.Treeview.Heading", background=COLORES["primario"], foreground=COLORES["blanco"],
                      font=(FUENTE, 10, "bold"), relief="flat", padding=_escalar_tupla((10, 8), escala))
    estilo.map("Boveda.Treeview.Heading", background=[("active", COLORES["primario_oscuro"])])
    estilo.map("Boveda.Treeview",
               background=[("selected", COLORES["primario_claro"])],
               foreground=[("selected", COLORES["texto"])])
