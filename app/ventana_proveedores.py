import tkinter as tk
from tkinter import ttk
from ventana_base import crear_menu
from api import llamar, ErrorApi
import personas
import desplegables

# Proveedores = personas con rol "proveedor". Si marcan "También compra", además tienen rol "cliente".
class VentanaProveedores(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Formulario proveedores")
        self.geometry("1020x600")
        crear_menu(self, ventana_actual="Proveedores")
        fuenteTitulo = ("Segoe UI", 10, "bold")
        self.esCliente = tk.IntVar()
        # aviso en rojo (errores que manda el servidor)
        self.labelAviso = tk.Label(self, text="", fg="red")
        self.labelAviso.grid(row=1, column=0, columnspan=7, sticky="w", padx=10)
        # ---------- Formulario ----------
        tk.Label(self, text="Datos del proveedor", font=fuenteTitulo).grid(row=2, column=0, columnspan=4, sticky="w", padx=10, pady=(12, 4))
        tk.Label(self, text="Nombre").grid(row=3, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaNombre = tk.Entry(self, width=18)
        self.cajaNombre.grid(row=3, column=3, sticky="w", pady=3)
        tk.Label(self, text="Página web").grid(row=3, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaPagina = tk.Entry(self, width=18)
        self.cajaPagina.grid(row=3, column=5, sticky="w", pady=3)
        tk.Label(self, text="CUIT").grid(row=4, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaCUIT = tk.Entry(self, width=12)
        self.cajaCUIT.grid(row=4, column=1, sticky="w", pady=3)
        tk.Label(self, text="Razón Social").grid(row=4, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaRazon = tk.Entry(self, width=18)
        self.cajaRazon.grid(row=4, column=3, sticky="w", pady=3)
        tk.Label(self, text="Ciudad").grid(row=4, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaCiudad = ttk.Combobox(self, width=17)
        self.cajaCiudad.grid(row=4, column=5, sticky="w", pady=3)
        tk.Label(self, text="Teléfono").grid(row=5, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaTelef = tk.Entry(self, width=12)
        self.cajaTelef.grid(row=5, column=1, sticky="w", pady=3)
        tk.Label(self, text="Código Postal").grid(row=5, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaCodpost = tk.Entry(self, width=18)
        self.cajaCodpost.grid(row=5, column=3, sticky="w", pady=3)
        tk.Label(self, text="Email").grid(row=5, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaEmail = tk.Entry(self, width=18)
        self.cajaEmail.grid(row=5, column=5, sticky="w", pady=3)
        tk.Checkbutton(self, text="También compra (es cliente)", variable=self.esCliente).grid(row=6, column=0, columnspan=3, sticky="w", padx=10, pady=3)
        # ---------- Botones ----------
        tk.Button(self, text="Insertar", command=self.guardar_base).grid(row=3, column=6, padx=15, pady=3, sticky="w")
        tk.Button(self, text="Modificar", command=self.modificar).grid(row=4, column=6, padx=15, pady=3, sticky="w")
        tk.Button(self, text="Eliminar", command=self.eliminar).grid(row=5, column=6, padx=15, pady=3, sticky="w")
        ttk.Separator(self, orient="horizontal").grid(row=7, column=0, columnspan=7, sticky="ew", padx=10, pady=8)
        # ---------- Tabla ----------
        tk.Label(self, text="Tabla de proveedores", font=fuenteTitulo).grid(row=8, column=0, columnspan=4, sticky="w", padx=10, pady=(0, 4))
        mostrar = ("Id", "Nombre", "Página web", "CUIT", "Razón Social", "Ciudad", "Teléfono", "Código Postal", "Email", "Roles")
        self.tabla = ttk.Treeview(self, columns=personas.COLUMNAS, displaycolumns=mostrar, show="headings", height=8)
        for col in mostrar:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=100)
        self.tabla.grid(row=9, column=0, columnspan=7, padx=10, sticky="ew")
        self.datos = {}  # fila completa de cada renglón, con los textos originales (conserva los ceros)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.cargar_tabla()

    # datos del formulario con los nombres que usa personas.py
    def leer_datos(self):
        return {"nombre": self.cajaNombre.get(), "pagina_web": self.cajaPagina.get(), "cuit": self.cajaCUIT.get(),
                "razon_social": self.cajaRazon.get(), "ciudad": self.cajaCiudad.get(), "telefono": self.cajaTelef.get(),
                "cp": self.cajaCodpost.get(), "mail": self.cajaEmail.get()}

    # pasa la fila elegida a las cajas
    def seleccionar(self, event):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.datos[seleccion[0]]
        self.limpiar_cajas()
        self.cajaNombre.insert(0, valores[personas.NOMBRE])
        self.cajaPagina.insert(0, valores[personas.WEB])
        self.cajaCUIT.insert(0, valores[personas.CUIT])
        self.cajaRazon.insert(0, valores[personas.RAZON])
        self.cajaCiudad.insert(0, valores[personas.CIUDAD])
        self.cajaTelef.insert(0, valores[personas.TELEFONO])
        self.cajaCodpost.insert(0, valores[personas.CP])
        self.cajaEmail.insert(0, valores[personas.MAIL])
        self.esCliente.set(1 if "cliente" in str(valores[personas.ROLES]) else 0)

    # alta de proveedor (y de cliente si está marcado)
    def guardar_base(self):
        roles = ["proveedor"]
        if self.esCliente.get():
            roles.append("cliente")
        try:
            llamar("personas_crear.php", {"datos": self.leer_datos(), "roles": roles})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.labelAviso.config(text="")
        self.cargar_tabla()
        self.limpiar_cajas()

    # modifica el proveedor elegido y ajusta su rol cliente según la casilla
    def modificar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        id_prov = self.datos[seleccion[0]][personas.ID]
        es_cliente = self.esCliente.get()
        try:
            llamar("personas_actualizar.php", {"id": id_prov, "datos": self.leer_datos(),
                                               "roles_dar": ["cliente"] if es_cliente else [],
                                               "roles_quitar": [] if es_cliente else ["cliente"]})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.labelAviso.config(text="")
        self.cargar_tabla()
        self.limpiar_cajas()

    # baja lógica: le saca el rol proveedor (si también es cliente, sigue como cliente)
    def eliminar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        ids = [self.datos[fila][personas.ID] for fila in seleccion]
        try:
            llamar("personas_baja.php", {"ids": ids, "roles": ["proveedor"]})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.labelAviso.config(text="")
        self.cargar_tabla()
        self.limpiar_cajas()

    def limpiar_cajas(self):
        for caja in (self.cajaNombre, self.cajaPagina, self.cajaCUIT, self.cajaRazon, self.cajaCiudad, self.cajaTelef, self.cajaCodpost, self.cajaEmail):
            caja.delete(0, tk.END)
        self.esCliente.set(0)

    # trae los proveedores habilitados
    def cargar_tabla(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        self.datos = {}
        try:
            registros = llamar("personas_listar.php", {"roles": ["proveedor"]})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        for registro in registros:
            fila = tuple("" if v is None else v for v in registro)
            self.datos[self.tabla.insert("", "end", values=fila)] = fila
        # la ciudad se elige de las que ya existen o se escribe una nueva
        self.cajaCiudad["values"] = desplegables.valores_distintos(self.datos.values(), personas.CIUDAD)
