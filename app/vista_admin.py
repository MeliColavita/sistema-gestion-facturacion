import tkinter as tk
from ventana_base import crear_menu, cerrar_sesion

# Panel que se abre cuando el rol elegido es "admin". El menú se filtra solo según permisos.py
class VentanaAdmin:
    def __init__(self, padre):
        self.ventana = tk.Toplevel(padre)
        self.ventana.title("Panel Administrador")
        self.ventana.geometry("900x500")
        tk.Label(self.ventana, text="Bienvenido, Administrador", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=6, pady=20)
        crear_menu(self.ventana, fila=1)
        tk.Button(self.ventana, text="Cerrar sesión", command=self.cerrar_sesion).grid(row=2, column=0, columnspan=6, pady=20)
        # la X del panel hace lo mismo que "Cerrar sesión" (si no, el login quedaría oculto y el programa corriendo invisible)
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar_sesion)

    # cierra los módulos abiertos y vuelve al login
    def cerrar_sesion(self):
        cerrar_sesion(self.ventana)