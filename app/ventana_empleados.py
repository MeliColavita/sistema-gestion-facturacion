import tkinter as tk
from tkinter import ttk
from ventana_base import crear_menu
from api import llamar, ErrorApi
import personas

# Empleados = personas con rol "vendedor" y/o "gerente". Usuario y contraseña les dan acceso al sistema.
class VentanaEmpleados(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Formulario empleados")
        self.geometry("1000x620")
        crear_menu(self, ventana_actual="Empleados")
        fuenteTitulo = ("Segoe UI", 10, "bold")
        self.esVendedor = tk.IntVar(value=1)
        self.esGerente = tk.IntVar()
        # aviso en rojo (reemplaza a los cuadros de error)
        self.labelAviso = tk.Label(self, text="", fg="red")
        self.labelAviso.grid(row=1, column=0, columnspan=7, sticky="w", padx=10)
        # ---------- Formulario ----------
        tk.Label(self, text="Datos del empleado", font=fuenteTitulo).grid(row=2, column=0, columnspan=4, sticky="w", padx=10, pady=(12, 4))
        tk.Label(self, text="Nombre").grid(row=3, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaNombre = tk.Entry(self, width=18)
        self.cajaNombre.grid(row=3, column=3, sticky="w", pady=3)
        tk.Label(self, text="Apellido").grid(row=3, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaApellido = tk.Entry(self, width=18)
        self.cajaApellido.grid(row=3, column=5, sticky="w", pady=3)
        tk.Label(self, text="DNI").grid(row=4, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaDNI = tk.Entry(self, width=12)
        self.cajaDNI.grid(row=4, column=1, sticky="w", pady=3)
        tk.Label(self, text="Teléfono").grid(row=4, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaTelef = tk.Entry(self, width=18)
        self.cajaTelef.grid(row=4, column=3, sticky="w", pady=3)
        tk.Label(self, text="Email").grid(row=4, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaEmail = tk.Entry(self, width=18)
        self.cajaEmail.grid(row=4, column=5, sticky="w", pady=3)
        tk.Label(self, text="Dirección").grid(row=5, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaDire = tk.Entry(self, width=12)
        self.cajaDire.grid(row=5, column=1, sticky="w", pady=3)
        tk.Label(self, text="Edad").grid(row=5, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaEdad = tk.Entry(self, width=18)
        self.cajaEdad.grid(row=5, column=3, sticky="w", pady=3)
        tk.Label(self, text="Departamento").grid(row=5, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaDep = tk.Entry(self, width=18)
        self.cajaDep.grid(row=5, column=5, sticky="w", pady=3)
        # acceso al sistema: usuario, contraseña y roles
        tk.Label(self, text="Usuario").grid(row=6, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaUsuario = tk.Entry(self, width=12)
        self.cajaUsuario.grid(row=6, column=1, sticky="w", pady=3)
        tk.Label(self, text="Contraseña").grid(row=6, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaClave = tk.Entry(self, width=18, show="*")
        self.cajaClave.grid(row=6, column=3, sticky="w", pady=3)
        tk.Checkbutton(self, text="Vendedor", variable=self.esVendedor).grid(row=6, column=4, sticky="w", padx=(15, 2), pady=3)
        tk.Checkbutton(self, text="Gerente", variable=self.esGerente).grid(row=6, column=5, sticky="w", pady=3)
        # ---------- Botones ----------
        tk.Button(self, text="Insertar", command=self.guardar_base).grid(row=3, column=6, padx=15, pady=3, sticky="w")
        tk.Button(self, text="Modificar", command=self.modificar).grid(row=4, column=6, padx=15, pady=3, sticky="w")
        tk.Button(self, text="Eliminar", command=self.eliminar).grid(row=5, column=6, padx=15, pady=3, sticky="w")
        ttk.Separator(self, orient="horizontal").grid(row=7, column=0, columnspan=7, sticky="ew", padx=10, pady=8)
        # ---------- Tabla ----------
        tk.Label(self, text="Tabla de empleados", font=fuenteTitulo).grid(row=8, column=0, columnspan=4, sticky="w", padx=10, pady=(0, 4))
        mostrar = ("Id", "Nombre", "Apellido", "DNI", "Teléfono", "Email", "Dirección", "Edad", "Departamento", "Usuario", "Roles")
        self.tabla = ttk.Treeview(self, columns=personas.COLUMNAS, displaycolumns=mostrar, show="headings", height=8)
        for col in mostrar:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=90)
        self.tabla.grid(row=9, column=0, columnspan=7, padx=10, sticky="ew")
        self.datos = {}  # fila completa de cada renglón, con los textos originales (conserva los ceros)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.cargar_tabla()

    # datos del formulario con los nombres que usa personas.py
    def leer_datos(self):
        datos = {"nombre": self.cajaNombre.get(), "apellido": self.cajaApellido.get(), "dni": self.cajaDNI.get(),
                 "telefono": self.cajaTelef.get(), "mail": self.cajaEmail.get(), "direccion": self.cajaDire.get(),
                 "edad": self.cajaEdad.get(), "departamento": self.cajaDep.get(), "usuario": self.cajaUsuario.get()}
        # la contraseña solo se cambia si se escribe una nueva
        if self.cajaClave.get():
            datos["contrasena"] = self.cajaClave.get()
        return datos

    # roles marcados en las casillas
    def leer_roles(self):
        roles = []
        if self.esVendedor.get():
            roles.append("vendedor")
        if self.esGerente.get():
            roles.append("gerente")
        return roles

    # chequea roles y edad; muestra el aviso en rojo si algo está mal (el usuario repetido lo controla el servidor)
    def datos_validos(self):
        edad = self.cajaEdad.get().strip()
        if not self.leer_roles():
            aviso = "Marcá al menos un rol (vendedor o gerente)"
        elif edad and not personas.es_entero(edad):
            aviso = "La edad tiene que ser un número entero"
        else:
            self.labelAviso.config(text="")
            return True
        self.labelAviso.config(text=aviso)
        return False

    # pasa la fila elegida a las cajas (la contraseña no se muestra)
    def seleccionar(self, event):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.datos[seleccion[0]]
        self.limpiar_cajas()
        self.cajaNombre.insert(0, valores[personas.NOMBRE])
        self.cajaApellido.insert(0, valores[personas.APELLIDO])
        self.cajaDNI.insert(0, valores[personas.DNI])
        self.cajaTelef.insert(0, valores[personas.TELEFONO])
        self.cajaEmail.insert(0, valores[personas.MAIL])
        self.cajaDire.insert(0, valores[personas.DIRECCION])
        self.cajaEdad.insert(0, valores[personas.EDAD])
        self.cajaDep.insert(0, valores[personas.DEPTO])
        self.cajaUsuario.insert(0, valores[personas.USUARIO])
        self.esVendedor.set(1 if "vendedor" in str(valores[personas.ROLES]) else 0)
        self.esGerente.set(1 if "gerente" in str(valores[personas.ROLES]) else 0)

    # alta de empleado con los roles marcados
    def guardar_base(self):
        if not self.datos_validos():
            return
        try:
            llamar("personas_crear.php", {"datos": self.leer_datos(), "roles": self.leer_roles()})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.cargar_tabla()
        self.limpiar_cajas()

    # modifica el empleado y ajusta sus roles según las casillas
    def modificar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        id_emp = self.datos[seleccion[0]][personas.ID]
        if not self.datos_validos():
            return
        roles = self.leer_roles()
        try:
            llamar("personas_actualizar.php", {"id": id_emp, "datos": self.leer_datos(), "roles_dar": roles,
                                               "roles_quitar": [rol for rol in ("vendedor", "gerente") if rol not in roles]})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.cargar_tabla()
        self.limpiar_cajas()

    # baja lógica: le saca los roles vendedor y gerente
    def eliminar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        ids = [self.datos[fila][personas.ID] for fila in seleccion]
        try:
            llamar("personas_baja.php", {"ids": ids, "roles": ["vendedor", "gerente"]})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.labelAviso.config(text="")
        self.cargar_tabla()
        self.limpiar_cajas()

    def limpiar_cajas(self):
        for caja in (self.cajaNombre, self.cajaApellido, self.cajaDNI, self.cajaTelef, self.cajaEmail, self.cajaDire, self.cajaEdad, self.cajaDep, self.cajaUsuario, self.cajaClave):
            caja.delete(0, tk.END)
        self.esVendedor.set(1)
        self.esGerente.set(0)

    # trae los empleados habilitados
    def cargar_tabla(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        self.datos = {}
        try:
            registros = llamar("personas_listar.php", {"roles": ["vendedor", "gerente"]})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        for registro in registros:
            fila = tuple("" if v is None else v for v in registro)
            self.datos[self.tabla.insert("", "end", values=fila)] = fila
