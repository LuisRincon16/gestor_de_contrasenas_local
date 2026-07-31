"""
principal.py

Punto de entrada del gestor de contraseñas local.

Para ejecutar el programa:
    python principal.py
"""

from interfaz.app import App, habilitar_dpi_alto_en_windows


def main():
    habilitar_dpi_alto_en_windows()
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
