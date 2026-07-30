"""
interfaz/estilos.py

Define los colores, fuentes y estilos ttk que usan todas las pantallas
de la interfaz, para que la apariencia sea moderna y consistente en
toda la aplicacion. No contiene logica del programa, solo apariencia.
"""

from tkinter import ttk

COLORES = {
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
}

FUENTE = "Segoe UI"


def aplicar_estilos(ventana):
    """Configura el tema ttk y todos los estilos personalizados. Se
    llama una sola vez, al iniciar la ventana principal (App)."""
    ventana.configure(bg=COLORES["fondo"])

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
                      font=(FUENTE, 10, "bold"), padding=(16, 10), borderwidth=0, focusthickness=0)
    estilo.map("Primario.TButton",
               background=[("active", COLORES["primario_oscuro"]), ("pressed", COLORES["primario_oscuro"])])

    estilo.configure("Secundario.TButton", background=COLORES["tarjeta"], foreground=COLORES["primario"],
                      font=(FUENTE, 10, "bold"), padding=(14, 9), borderwidth=1, relief="solid", focusthickness=0)
    estilo.map("Secundario.TButton",
               background=[("active", COLORES["primario_claro"])],
               bordercolor=[("!disabled", COLORES["primario"])])

    estilo.configure("Peligro.TButton", background=COLORES["peligro"], foreground=COLORES["blanco"],
                      font=(FUENTE, 10, "bold"), padding=(14, 9), borderwidth=0, focusthickness=0)
    estilo.map("Peligro.TButton",
               background=[("active", COLORES["peligro_oscuro"]), ("pressed", COLORES["peligro_oscuro"])])

    estilo.configure("Texto.TButton", background=COLORES["fondo"], foreground=COLORES["texto_secundario"],
                      font=(FUENTE, 9, "bold"), padding=(10, 8), borderwidth=0, focusthickness=0)
    estilo.map("Texto.TButton", foreground=[("active", COLORES["primario"])])

    # ---- Campos de entrada -------------------------------------------------------
    estilo.configure("TEntry", fieldbackground=COLORES["blanco"], bordercolor=COLORES["borde"],
                      lightcolor=COLORES["borde"], darkcolor=COLORES["borde"], borderwidth=1,
                      padding=8, font=(FUENTE, 10))
    estilo.map("TEntry", bordercolor=[("focus", COLORES["primario"])])

    estilo.configure("TSpinbox", fieldbackground=COLORES["blanco"], padding=6, font=(FUENTE, 10))

    estilo.configure("TCheckbutton", background=COLORES["tarjeta"], foreground=COLORES["texto"], font=(FUENTE, 10))
    estilo.map("TCheckbutton", background=[("active", COLORES["tarjeta"])])

    # ---- Tabla de credenciales --------------------------------------------------
    estilo.configure("Boveda.Treeview", background=COLORES["tarjeta"], fieldbackground=COLORES["tarjeta"],
                      foreground=COLORES["texto"], rowheight=34, borderwidth=0, font=(FUENTE, 10))
    estilo.configure("Boveda.Treeview.Heading", background=COLORES["primario"], foreground=COLORES["blanco"],
                      font=(FUENTE, 10, "bold"), relief="flat", padding=(10, 8))
    estilo.map("Boveda.Treeview.Heading", background=[("active", COLORES["primario_oscuro"])])
    estilo.map("Boveda.Treeview",
               background=[("selected", COLORES["primario_claro"])],
               foreground=[("selected", COLORES["texto"])])
