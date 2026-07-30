"""
interfaz/dialogos.py

Ventanas emergentes: una para agregar o editar una credencial, y otra
para generar una contraseña segura.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from back.generador_contrasenas import generar_contrasena
from .estilos import COLORES


class DialogoCredencial(tk.Toplevel):
    """Ventana para crear o editar una credencial. Cuando se cierra bien
    (se le da click a "Guardar"), self.resultado queda con un diccionario
    {sitio, usuario, contrasena, notas}."""

    def __init__(self, ventana_padre, credencial=None):
        super().__init__(ventana_padre, bg=COLORES["tarjeta"])
        self.title("Editar credencial" if credencial else "Nueva credencial")
        self.resizable(False, False)
        self.resultado = None
        self.grab_set()  # bloquea la ventana de atras mientras esta abierta

        espacio = {"padx": 24, "pady": (0, 4)}

        contenedor = ttk.Frame(self, style="Tarjeta.TFrame", padding=24)
        contenedor.pack(fill="both", expand=True)

        ttk.Label(
            contenedor,
            text="Editar credencial" if credencial else "Nueva credencial",
            style="TituloTarjeta.TLabel",
            font=("Segoe UI", 14, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 16))

        self.var_sitio = tk.StringVar(value=credencial.sitio if credencial else "")
        self.var_usuario = tk.StringVar(value=credencial.usuario if credencial else "")
        self.var_contrasena = tk.StringVar(value=credencial.contrasena if credencial else "")

        ttk.Label(contenedor, text="SITIO / SERVICIO", style="CampoTitulo.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Entry(contenedor, textvariable=self.var_sitio, width=38).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 12), ipady=2)

        ttk.Label(contenedor, text="USUARIO / CORREO", style="CampoTitulo.TLabel").grid(row=3, column=0, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Entry(contenedor, textvariable=self.var_usuario, width=38).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(0, 12), ipady=2)

        ttk.Label(contenedor, text="CONTRASEÑA", style="CampoTitulo.TLabel").grid(row=5, column=0, columnspan=2, sticky="w", pady=(0, 4))
        marco_contrasena = ttk.Frame(contenedor, style="Tarjeta.TFrame")
        marco_contrasena.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(0, 4))
        self.entrada_contrasena = ttk.Entry(
            marco_contrasena, textvariable=self.var_contrasena, show="•", width=24
        )
        self.entrada_contrasena.pack(side="left", ipady=2, fill="x", expand=True)
        ttk.Button(marco_contrasena, text="Generar", style="Secundario.TButton", command=self._abrir_generador).pack(side="left", padx=(8, 0))

        self.var_mostrar = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            contenedor, text="Mostrar contraseña", variable=self.var_mostrar, command=self._alternar_mostrar
        ).grid(row=7, column=0, columnspan=2, sticky="w", pady=(2, 12))

        ttk.Label(contenedor, text="NOTAS", style="CampoTitulo.TLabel").grid(row=8, column=0, columnspan=2, sticky="w", pady=(0, 4))
        self.texto_notas = tk.Text(
            contenedor, width=38, height=4, font=("Segoe UI", 10),
            relief="solid", borderwidth=1, highlightthickness=0,
        )
        self.texto_notas.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        if credencial:
            self.texto_notas.insert("1.0", credencial.notas)

        marco_botones = ttk.Frame(contenedor, style="Tarjeta.TFrame")
        marco_botones.grid(row=10, column=0, columnspan=2, sticky="e")
        ttk.Button(marco_botones, text="Cancelar", style="Secundario.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(marco_botones, text="Guardar", style="Primario.TButton", command=self._guardar).pack(side="right")

        self.wait_window(self)

    def _alternar_mostrar(self):
        self.entrada_contrasena.config(show="" if self.var_mostrar.get() else "•")

    def _abrir_generador(self):
        dialogo = DialogoGeneradorContrasenas(self)
        if dialogo.resultado:
            self.var_contrasena.set(dialogo.resultado)

    def _guardar(self):
        sitio = self.var_sitio.get().strip()
        usuario = self.var_usuario.get().strip()
        contrasena = self.var_contrasena.get()
        notas = self.texto_notas.get("1.0", "end").strip()

        if not sitio or not usuario or not contrasena:
            messagebox.showwarning(
                "Campos incompletos", "Sitio, usuario y contraseña son obligatorios.", parent=self
            )
            return

        self.resultado = {
            "sitio": sitio,
            "usuario": usuario,
            "contrasena": contrasena,
            "notas": notas,
        }
        self.destroy()


class DialogoGeneradorContrasenas(tk.Toplevel):
    """Ventana para generar una contraseña segura con opciones configurables."""

    def __init__(self, ventana_padre):
        super().__init__(ventana_padre, bg=COLORES["tarjeta"])
        self.title("Generar contraseña segura")
        self.resizable(False, False)
        self.resultado = None
        self.grab_set()

        contenedor = ttk.Frame(self, style="Tarjeta.TFrame", padding=24)
        contenedor.pack(fill="both", expand=True)

        ttk.Label(
            contenedor, text="Generar contraseña segura", style="TituloTarjeta.TLabel", font=("Segoe UI", 14, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 16))

        self.var_longitud = tk.IntVar(value=16)
        self.var_mayusculas = tk.BooleanVar(value=True)
        self.var_minusculas = tk.BooleanVar(value=True)
        self.var_numeros = tk.BooleanVar(value=True)
        self.var_simbolos = tk.BooleanVar(value=True)
        self.var_vista_previa = tk.StringVar(value="")

        ttk.Label(contenedor, text="LONGITUD", style="CampoTitulo.TLabel").grid(row=1, column=0, sticky="w", pady=(0, 4))
        ttk.Spinbox(contenedor, from_=4, to=64, textvariable=self.var_longitud, width=6).grid(
            row=1, column=1, sticky="e", pady=(0, 4)
        )

        ttk.Checkbutton(contenedor, text="Mayúsculas (A-Z)", variable=self.var_mayusculas).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=4
        )
        ttk.Checkbutton(contenedor, text="Minúsculas (a-z)", variable=self.var_minusculas).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=4
        )
        ttk.Checkbutton(contenedor, text="Números (0-9)", variable=self.var_numeros).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=4
        )
        ttk.Checkbutton(contenedor, text="Símbolos (!@#...)", variable=self.var_simbolos).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=4
        )

        vista_previa = ttk.Entry(
            contenedor, textvariable=self.var_vista_previa, width=36, state="readonly",
            font=("Consolas", 11, "bold"), justify="center",
        )
        vista_previa.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(14, 16), ipady=6)

        marco_botones = ttk.Frame(contenedor, style="Tarjeta.TFrame")
        marco_botones.grid(row=7, column=0, columnspan=2, sticky="ew")
        ttk.Button(marco_botones, text="Cancelar", style="Secundario.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(marco_botones, text="Usar esta", style="Primario.TButton", command=self._usar).pack(side="right")
        ttk.Button(marco_botones, text="🔄 Generar", style="Secundario.TButton", command=self._generar).pack(side="left")

        self._generar()
        self.wait_window(self)

    def _generar(self):
        try:
            contrasena = generar_contrasena(
                longitud=self.var_longitud.get(),
                usar_mayusculas=self.var_mayusculas.get(),
                usar_minusculas=self.var_minusculas.get(),
                usar_numeros=self.var_numeros.get(),
                usar_simbolos=self.var_simbolos.get(),
            )
        except ValueError as error:
            messagebox.showwarning("Opciones inválidas", str(error), parent=self)
            return
        self.var_vista_previa.set(contrasena)

    def _usar(self):
        if not self.var_vista_previa.get():
            self._generar()
        self.resultado = self.var_vista_previa.get()
        self.destroy()
