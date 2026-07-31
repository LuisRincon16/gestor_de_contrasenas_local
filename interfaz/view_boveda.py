"""
interfaz/vista_boveda.py

Pantalla principal, una vez que la boveda ya esta desbloqueada: muestra
la lista de credenciales guardadas y permite agregar, editar y eliminar.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk

from .dialogos import DialogoCredencial
from .estilos import COLORES


class VistaBoveda(tk.Frame):
    def __init__(self, ventana_principal, boveda):
        super().__init__(ventana_principal, bg=COLORES["fondo"])
        self.ventana_principal = ventana_principal
        self.boveda = boveda
        self.contrasenas_visibles = False

        contenido = ttk.Frame(self, style="Fondo.TFrame", padding=24)
        contenido.pack(fill="both", expand=True)

        barra_superior = ttk.Frame(contenido, style="Fondo.TFrame")
        barra_superior.pack(fill="x", pady=(0, 18))
        ttk.Label(barra_superior, text="🔑 Mis credenciales", style="Titulo.TLabel").pack(side="left")
        ttk.Button(barra_superior, text="Cerrar sesión", style="Secundario.TButton", command=self._cerrar_sesion).pack(side="right")
        ttk.Button(barra_superior, text="Guardar ahora", style="Primario.TButton", command=self._guardar).pack(side="right", padx=8)

        self.entrada_busqueda = ctk.CTkEntry(
            barra_superior,
            width=180,
            height=38,
            corner_radius=6,
            border_width=1,
            placeholder_text=" Buscar sitio...",
            fg_color=COLORES["entry_fondo"],
            border_color=COLORES["entry_borde"],
            text_color=COLORES["texto"],
            bg_color=COLORES["fondo"]
        )
        self.entrada_busqueda.pack(side="right", padx=(0, 2))
        self.entrada_busqueda.bind("<KeyRelease>",lambda e: self._actualizar_tabla())

        marco_tabla = ttk.Frame(contenido, style="Tarjeta.TFrame", padding=1)
        marco_tabla.pack(fill="both", expand=True)

        columnas = ("sitio", "usuario", "contrasena")
        self.tabla = ttk.Treeview(
            marco_tabla, columns=columnas, show="headings", selectmode="browse", style="Boveda.Treeview"
        )
        self.tabla.heading("sitio", text="Sitio")
        self.tabla.heading("usuario", text="Usuario")
        self.tabla.heading("contrasena", text="Contraseña")
        self.tabla.column("sitio", width=240)
        self.tabla.column("usuario", width=240)
        self.tabla.column("contrasena", width=160)

        self.scroll = ctk.CTkScrollbar(
            marco_tabla,
            orientation="vertical",
            command=self.tabla.yview,
            fg_color=COLORES["scroll_fondo"],
            button_color=COLORES["scroll_boton"],
            button_hover_color=COLORES["primario_oscuro"]
        )
        self.tabla.configure(yscrollcommand=self.scroll.set)
        self.scroll.pack(side="right", fill="y")
        self.tabla.pack(fill="both", expand=True, padx=1, pady=1)

        self.tabla.tag_configure("par", background=COLORES["fondo"])
        self.tabla.tag_configure("impar", background=COLORES["tarjeta"])

        barra_botones = ttk.Frame(contenido, style="Fondo.TFrame")
        barra_botones.pack(fill="x", pady=(18, 0))
        ttk.Button(barra_botones, text="＋ Agregar", style="Primario.TButton", command=self._agregar).pack(side="left")
        ttk.Button(barra_botones, text="Editar", style="Secundario.TButton", command=self._editar_seleccionada).pack(side="left", padx=8)
        ttk.Button(barra_botones, text="Eliminar", style="Peligro.TButton", command=self._eliminar_seleccionada).pack(side="left")
        ttk.Button(
            barra_botones, text="📋 Copiar contraseña", style="Secundario.TButton", command=self._copiar_contrasena
        ).pack(side="left", padx=8)
        ttk.Button(
            barra_botones, text="👁  Mostrar/Ocultar contraseñas", style="Texto.TButton", command=self._alternar_contrasenas
        ).pack(side="right")

        # Tambien se puede copiar la contraseña con doble clic sobre la
        # columna correspondiente, ademas del boton de arriba.
        self.tabla.bind("<Double-1>", self._al_hacer_doble_clic)

        self._actualizar_tabla()

    # ------------------------------------------------------------------

    def _actualizar_tabla(self):
        self.tabla.delete(*self.tabla.get_children())
        texto = self.entrada_busqueda.get().strip().lower()
        credenciales = self.boveda.listar_credenciales()
        if texto:
            credenciales = [
                c for c in credenciales
                if texto in c.sitio.strip().lower()
            ]
        for indice, credencial in enumerate(credenciales):
            contrasena_mostrada = credencial.contrasena if self.contrasenas_visibles else "•" * 8
            etiqueta = "par" if indice % 2 == 0 else "impar"
            self.tabla.insert(
                "", "end", iid=credencial.id,
                values=(credencial.sitio, credencial.usuario, contrasena_mostrada),
                tags=(etiqueta,),
            )

    def _alternar_contrasenas(self):
        self.contrasenas_visibles = not self.contrasenas_visibles
        self._actualizar_tabla()

    def _id_seleccionado(self):
        seleccion = self.tabla.selection()
        return seleccion[0] if seleccion else None

    def _al_hacer_doble_clic(self, evento):
        # Si el doble clic fue sobre la columna de contraseña, copiarla
        # directamente; en cualquier otro caso, abrir la edición como
        # antes.
        columna = self.tabla.identify_column(evento.x)
        if columna == "#3":
            self._copiar_contrasena()
        else:
            self._editar_seleccionada()

    def _copiar_contrasena(self):
        id_credencial = self._id_seleccionado()
        if not id_credencial:
            messagebox.showinfo("Sin selección", "Selecciona una credencial primero.")
            return
        credencial = self.boveda.obtener_credencial(id_credencial)

        ventana = self.ventana_principal
        ventana.clipboard_clear()
        ventana.clipboard_append(credencial.contrasena)

        # Por seguridad, la contraseña se borra sola del portapapeles a
        # los 20 segundos, pero solo si el usuario no copió otra cosa
        # encima mientras tanto.
        SEGUNDOS_LIMPIEZA = 20

        def _limpiar_portapapeles():
            try:
                if ventana.clipboard_get() == credencial.contrasena:
                    ventana.clipboard_clear()
            except tk.TclError:
                pass  # el portapapeles ya estaba vacío

        ventana.after(SEGUNDOS_LIMPIEZA * 1000, _limpiar_portapapeles)
        messagebox.showinfo(
            "Copiado",
            f"Contraseña de «{credencial.sitio}» copiada al portapapeles.\n"
            f"Se borrará sola en {SEGUNDOS_LIMPIEZA} segundos.",
        )

    # ------------------------------------------------------------------

    def _agregar(self):
        dialogo = DialogoCredencial(self)
        if dialogo.resultado:
            self.boveda.agregar_credencial(**dialogo.resultado)
            self._actualizar_tabla()

    def _editar_seleccionada(self):
        id_credencial = self._id_seleccionado()
        if not id_credencial:
            messagebox.showinfo("Sin selección", "Selecciona una credencial primero.")
            return
        credencial = self.boveda.obtener_credencial(id_credencial)
        dialogo = DialogoCredencial(self, credencial=credencial)
        if dialogo.resultado:
            self.boveda.actualizar_credencial(id_credencial, **dialogo.resultado)
            self._actualizar_tabla()

    def _eliminar_seleccionada(self):
        id_credencial = self._id_seleccionado()
        if not id_credencial:
            messagebox.showinfo("Sin selección", "Selecciona una credencial primero.")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar esta credencial?"):
            self.boveda.eliminar_credencial(id_credencial)
            self._actualizar_tabla()

    # ------------------------------------------------------------------

    def _guardar(self):
        try:
            self.boveda.guardar()
            messagebox.showinfo("Guardado", "Los cambios se guardaron correctamente en info.enc.")
        except Exception as error:
            messagebox.showerror("Error al guardar", str(error))

    def _cerrar_sesion(self):
        if messagebox.askyesno("Cerrar sesión", "¿Guardar cambios y cerrar sesión?"):
            self._guardar()
            self.boveda.bloquear()
            self.ventana_principal.mostrar_inicio()
