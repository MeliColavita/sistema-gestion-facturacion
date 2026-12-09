import tkinter as tk
from ventana_base import crear_menu

# Ventana principal de prueba (sin login)
ventana = tk.Tk()
ventana.title("Principal")
ventana.geometry("400x400")
tk.Label(ventana, text="Página principal").grid(row=0, column=0)
crear_menu(ventana, fila=2)
ventana.mainloop()
