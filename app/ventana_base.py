import tkinter as tk
import sesion
from permisos import tiene_permiso

# Módulo abierto en este momento (solo hay uno a la vez). Se cierra al abrir otro o al cerrar sesión
modulo_abierto = None

# Dibuja los botones de navegación, solo con los módulos que el rol de la sesión puede usar
def crear_menu(ventana, ventana_actual=None, fila=0):
    botones = [
        ("Empleados", abrir_empleados),
        ("Clientes", abrir_clientes),
        ("Stock", abrir_stock),
        ("Proveedores", abrir_proveedor),
        ("Facturación", abrir_facturacion),
        ("Análisis", abrir_analisis),
    ]
    botones_permitidos = [(texto, funcion) for texto, funcion in botones if tiene_permiso(sesion.nivel_actual, texto)]
    for columna, (texto, funcion) in enumerate(botones_permitidos):
        if texto == ventana_actual:
            tk.Button(ventana, text=texto).grid(row=fila, column=columna)
        else:
            tk.Button(ventana, text=texto, command=lambda f=funcion, v=ventana: navegar(v, f)).grid(row=fila, column=columna)

# Abre el módulo nuevo y cierra el que estaba abierto (el panel no se cierra).
# El módulo nuevo cuelga de la raíz (el login oculto) y no de la ventana actual:
# en Tkinter, al destruir una ventana se destruyen también sus hijas.
def navegar(ventana, abrir):
    global modulo_abierto
    raiz = ventana.nametowidget(".")
    nueva = abrir(raiz)
    cerrar_modulo()
    modulo_abierto = nueva

# Cierra el módulo abierto, si hay alguno (también si la persona ya lo cerró con la X)
def cerrar_modulo():
    global modulo_abierto
    if modulo_abierto is not None and modulo_abierto.winfo_exists():
        modulo_abierto.destroy()
    modulo_abierto = None

# Cierra el módulo abierto y el panel, y vuelve al login. Lo usan los tres paneles
def cerrar_sesion(panel):
    cerrar_modulo()
    raiz = panel.master
    panel.destroy()
    raiz.deiconify()

# Funciones para abrir cada ventana (el import va adentro para evitar imports circulares). Devuelven la ventana creada
def abrir_empleados(parent):
    from ventana_empleados import VentanaEmpleados
    return VentanaEmpleados(parent)

def abrir_clientes(parent):
    from ventana_clientes import VentanaClientes
    return VentanaClientes(parent)

def abrir_stock(parent):
    from ventana_stock import VentanaStock
    return VentanaStock(parent)

def abrir_proveedor(parent):
    from ventana_proveedores import VentanaProveedores
    return VentanaProveedores(parent)

def abrir_facturacion(parent):
    from ventana_facturacion import VentanaFacturacion
    return VentanaFacturacion(parent)

def abrir_analisis(parent):
    from ventana_analisis import VentanaAnalisis
    return VentanaAnalisis(parent)