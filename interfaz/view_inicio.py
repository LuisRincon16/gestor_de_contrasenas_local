"""
interfaz/vista_inicio.py

Pantalla para crear la boveda (la primera vez que se usa el programa) o
para iniciar sesion (cuando la boveda ya existe).
"""

import tkinter as tk
from tkinter import ttk, messagebox

from back.boveda import ErrorContrasenaIncorrecta
from .estilos import COLORES


class VistaInicio(tk.Frame):
    def __init__(self, ventana_principal, creando, al_ingresar):
        super().__init__(ventana_principal, bg=COLORES["fondo"])
        self.ventana_principal = ventana_principal
        self.creando = creando
        self.al_ingresar = al_ingresar

        # Tarjeta blanca centrada sobre el fondo gris, con el formulario.
        tarjeta = ttk.Frame(self, style="Tarjeta.TFrame", padding=40)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(tarjeta, text="🔒", style="TituloTarjeta.TLabel", font=("Segoe UI", 34)).pack(pady=(0, 8))

        titulo = "Crear nueva bóveda" if creando else "Iniciar sesión"
        ttk.Label(tarjeta, text=titulo, style="TituloTarjeta.TLabel").pack(pady=(0, 8))

        if creando:
            ttk.Label(
                tarjeta,
                text="No se encontró ninguna bóveda. Crea una contraseña maestra\n"
                     "para proteger tus credenciales. ¡No la olvides, no se puede recuperar!",
                style="Subtitulo.TLabel",
            ).pack(pady=(0, 24))
        else:
            ttk.Label(
                tarjeta,
                text="Ingresa tu contraseña maestra para continuar",
                style="Subtitulo.TLabel",
            ).pack(pady=(0, 24))

        ttk.Label(tarjeta, text="CONTRASEÑA MAESTRA", style="CampoTitulo.TLabel").pack(anchor="w")
        self.var_contrasena = tk.StringVar()
        self.entrada_contrasena = ttk.Entry(tarjeta, textvariable=self.var_contrasena, show="•", width=34)
        self.entrada_contrasena.pack(pady=(6, 16), ipady=3)
        self.entrada_contrasena.focus()

        if creando:
            ttk.Label(tarjeta, text="CONFIRMAR CONTRASEÑA MAESTRA", style="CampoTitulo.TLabel").pack(anchor="w")
            self.var_confirmar = tk.StringVar()
            self.entrada_confirmar = ttk.Entry(tarjeta, textvariable=self.var_confirmar, show="•", width=34)
            self.entrada_confirmar.pack(pady=(6, 22), ipady=3)

        texto_boton = "Crear bóveda" if creando else "Ingresar"
        ttk.Button(tarjeta, text=texto_boton, style="Primario.TButton", command=self._enviar).pack(fill="x", pady=(4, 0), ipady=2)

        self.entrada_contrasena.bind("<Return>", lambda evento: self._enviar())

    def _enviar(self):
        contrasena = self.var_contrasena.get()

        if not contrasena:
            messagebox.showwarning("Campo vacío", "Debes ingresar una contraseña maestra.")
            return

        if self.creando:
            if len(contrasena) < 8:
                messagebox.showwarning(
                    "Contraseña débil",
                    "La contraseña maestra debe tener al menos 8 caracteres.",
                )
                return
            if contrasena != self.var_confirmar.get():
                messagebox.showwarning("No coincide", "Las contraseñas no coinciden.")
                return
            self.ventana_principal.boveda.crear(contrasena)
            self.al_ingresar()
        else:
            try:
                self.ventana_principal.boveda.desbloquear(contrasena)
            except ErrorContrasenaIncorrecta:
                messagebox.showerror(
                    "Contraseña incorrecta",
                    "La contraseña ingresada es incorrecta, o el archivo info.enc\n"
                    "fue modificado.",
                )
                return
            except Exception as error:
                messagebox.showerror("Error", f"No se pudo abrir la bóveda:\n{error}")
                return
            self.al_ingresar()
