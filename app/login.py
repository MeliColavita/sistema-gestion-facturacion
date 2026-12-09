import tkinter as tk
from tkinter import ttk
from api import llamar, ErrorApi
from permisos import PERMISOS
import sesion
from vista_admin import VentanaAdmin
from vista_gerente import VentanaGerente
from vista_vendedor import VentanaVendedor

# Valida usuario y contraseña. Si la persona tiene varios roles con acceso, elige con cuál entrar
def iniciar_sesion():
    comboRol.grid_remove()
    botonRol.grid_remove()
    # login.php devuelve una fila [id, usuario, rol] por cada rol habilitado del usuario
    try:
        filas = llamar("login.php", {"usuario": cajaUsuario.get(), "contrasena": cajaContrasena.get()})
    except ErrorApi as error:
        labelMensaje.config(text=str(error), fg="red")
        return
    # solo cuentan los roles que tienen panel (admin, gerente, vendedor)
    roles = [fila[2] for fila in filas if fila[2] in PERMISOS]
    if not filas:
        labelMensaje.config(text="Usuario o contraseña incorrectos", fg="red")
    elif not roles:
        labelMensaje.config(text="Este usuario no tiene acceso al sistema", fg="red")
    else:
        sesion.id_usuario_actual = filas[0][0]
        sesion.usuario_actual = filas[0][1]
        if len(roles) == 1:
            entrar(roles[0])
        else:
            labelMensaje.config(text="Elegí con qué rol querés ingresar", fg="black")
            comboRol["values"] = roles
            comboRol.current(0)
            comboRol.grid()
            botonRol.grid()

# Guarda el rol elegido en la sesión y abre su panel
def entrar(rol):
    sesion.nivel_actual = rol
    cajaUsuario.delete(0, tk.END)
    cajaContrasena.delete(0, tk.END)
    labelMensaje.config(text="")
    comboRol.grid_remove()
    botonRol.grid_remove()
    ventana.withdraw()
    if rol == "admin":
        VentanaAdmin(ventana)
    elif rol == "gerente":
        VentanaGerente(ventana)
    elif rol == "vendedor":
        VentanaVendedor(ventana)

ventana = tk.Tk()
ventana.title("Login")
ventana.geometry("320x260")
tk.Label(ventana, text="Usuario").grid(row=0, column=0, padx=10, pady=10)
cajaUsuario = tk.Entry(ventana)
cajaUsuario.grid(row=0, column=1, padx=10, pady=10)
tk.Label(ventana, text="Contraseña").grid(row=1, column=0, padx=10, pady=10)
cajaContrasena = tk.Entry(ventana, show="*")
cajaContrasena.grid(row=1, column=1, padx=10, pady=10)
tk.Button(ventana, text="Ingresar", command=iniciar_sesion).grid(row=2, column=0, columnspan=2, pady=10)
labelMensaje = tk.Label(ventana, text="", wraplength=300)
labelMensaje.grid(row=3, column=0, columnspan=2)
# selector de rol: aparece solo si la persona tiene más de uno
comboRol = ttk.Combobox(ventana, state="readonly")
comboRol.grid(row=4, column=0, columnspan=2, pady=5)
botonRol = tk.Button(ventana, text="Entrar con este rol", command=lambda: entrar(comboRol.get()))
botonRol.grid(row=5, column=0, columnspan=2, pady=5)
comboRol.grid_remove()
botonRol.grid_remove()
ventana.mainloop()
