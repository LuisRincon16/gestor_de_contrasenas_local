"""
principal.py

Punto de entrada del gestor de contraseñas local.

Para ejecutar el programa:
    python principal.py
"""

from interfaz.app import App


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
