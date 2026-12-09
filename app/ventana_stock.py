import tkinter as tk
from tkinter import ttk
from ventana_base import crear_menu
from api import llamar, ErrorApi
import personas
import desplegables

# Esta ventana ya no toca la base: manda los datos a api/stock_*.php. Tablas que usa el servidor:
#   productos            -> datos fijos (nombre, tipo, precio, proveedor)
#   productoxcantidad    -> cantidad y estado vigente
#   productoxubicaciones -> dónde está el producto
#   estados / ubicaciones -> catálogos de texto
# productos guarda dos FK "adelantados" (id_cantidad e id_ubicacion) a la fila vigente de cada tabla intermedia.
class VentanaStock(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Formulario stock")
        self.geometry("1000x550")
        crear_menu(self, ventana_actual="Stock")
        fuenteTitulo = ("Segoe UI", 10, "bold")
        # aviso en rojo (reemplaza a los cuadros de error)
        self.labelAviso = tk.Label(self, text="", fg="red")
        self.labelAviso.grid(row=1, column=0, columnspan=7, sticky="w", padx=10)
        # ---------- Formulario ----------
        tk.Label(self, text="Datos del producto", font=fuenteTitulo).grid(row=2, column=0, columnspan=4, sticky="w", padx=10, pady=(12, 4))
        tk.Label(self, text="Nombre").grid(row=3, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaDesc = tk.Entry(self, width=18)
        self.cajaDesc.grid(row=3, column=3, sticky="w", pady=3)
        tk.Label(self, text="Proveedor").grid(row=3, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaProv = desplegables.ComboId(self, width=18)
        self.cajaProv.grid(row=3, column=5, sticky="w", pady=3)
        tk.Label(self, text="Tipo").grid(row=4, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaTipo = ttk.Combobox(self, width=12)
        self.cajaTipo.grid(row=4, column=1, sticky="w", pady=3)
        tk.Label(self, text="Precio").grid(row=4, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaPrecio = tk.Entry(self, width=18)
        self.cajaPrecio.grid(row=4, column=3, sticky="w", pady=3)
        tk.Label(self, text="Cantidad").grid(row=4, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaCant = tk.Entry(self, width=18)
        self.cajaCant.grid(row=4, column=5, sticky="w", pady=3)
        # tipo, estado y ubicación: se elige uno que ya existe o se escribe uno nuevo (si no está en su catálogo se crea solo)
        tk.Label(self, text="Estado").grid(row=5, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaEstado = ttk.Combobox(self, width=12)
        self.cajaEstado.grid(row=5, column=1, sticky="w", pady=3)
        tk.Label(self, text="Ubicación").grid(row=5, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaUbicacion = ttk.Combobox(self, width=18)
        self.cajaUbicacion.grid(row=5, column=3, sticky="w", pady=3)
        # ---------- Botones ----------
        tk.Button(self, text="Insertar", command=self.guardar_base).grid(row=3, column=6, padx=15, pady=3, sticky="w")
        tk.Button(self, text="Modificar", command=self.modificar).grid(row=4, column=6, padx=15, pady=3, sticky="w")
        tk.Button(self, text="Eliminar", command=self.eliminar).grid(row=5, column=6, padx=15, pady=3, sticky="w")
        ttk.Separator(self, orient="horizontal").grid(row=6, column=0, columnspan=7, sticky="ew", padx=10, pady=8)
        # ---------- Tabla ----------
        tk.Label(self, text="Tabla de productos", font=fuenteTitulo).grid(row=7, column=0, columnspan=4, sticky="w", padx=10, pady=(0, 4))
        columnas = ("Id", "Nombre", "Id Proveedor", "Tipo", "Precio", "Cantidad", "Estado", "Ubicación")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", height=8)
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=100)
        self.tabla.grid(row=8, column=0, columnspan=7, padx=10, sticky="ew")
        self.datos = {}  # fila completa de cada renglón, con los textos originales (conserva los ceros)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.cargar_proveedores()
        self.cargar_tabla()

    # llena el desplegable de proveedores
    def cargar_proveedores(self):
        try:
            self.cajaProv.cargar(desplegables.proveedores())
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))

    # pasa la fila elegida a las cajas
    def seleccionar(self, event):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.datos[seleccion[0]]
        self.limpiar_cajas()
        self.cajaDesc.insert(0, str(valores[1]))
        self.cajaProv.elegir(valores[2])
        self.cajaTipo.insert(0, str(valores[3]))
        self.cajaPrecio.insert(0, str(valores[4]))
        self.cajaCant.insert(0, str(valores[5]))
        self.cajaEstado.insert(0, str(valores[6]))
        self.cajaUbicacion.insert(0, str(valores[7]))

    # chequea el formulario; muestra el aviso en rojo si algo está mal
    def datos_validos(self):
        precio = self.cajaPrecio.get().strip()
        cantidad = self.cajaCant.get().strip()
        if not self.cajaDesc.get().strip():
            aviso = "Falta el nombre del producto"
        elif precio and not personas.es_decimal(precio):
            aviso = "El precio tiene que ser un número"
        elif cantidad and not personas.es_entero(cantidad):
            aviso = "La cantidad tiene que ser un número entero"
        else:
            self.labelAviso.config(text="")
            return True
        self.labelAviso.config(text=aviso)
        return False

    # lo que eligió o escribió la persona; el servidor lo valida (incluido que el proveedor sea un proveedor) y lo convierte
    def datos_formulario(self):
        return {"nombre": self.cajaDesc.get().strip(), "tipo": self.cajaTipo.get(), "precio": self.cajaPrecio.get().strip(),
                "id_proveedor": self.cajaProv.obtener_id(), "cantidad": self.cajaCant.get().strip(),
                "estado": self.cajaEstado.get(), "ubicacion": self.cajaUbicacion.get()}

    # alta de producto (estos 4 pasos ahora los hace api/stock_guardar.php):
    #   1) busco/creo estado y ubicación en sus catálogos
    #   2) inserto el producto con id_cantidad e id_ubicacion vacíos
    #   3) inserto productoxcantidad y productoxubicaciones
    #   4) completo productos.id_cantidad / id_ubicacion con esos ids
    def guardar_base(self):
        if not self.datos_validos():
            return
        try:
            llamar("stock_guardar.php", self.datos_formulario())
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.cargar_tabla()
        self.limpiar_cajas()

    # modifica datos fijos, cantidad/estado y ubicación del producto elegido
    def modificar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        if not self.datos_validos():
            return
        datos = self.datos_formulario()
        datos["id"] = self.datos[seleccion[0]][0]
        try:
            llamar("stock_modificar.php", datos)
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.cargar_tabla()
        self.limpiar_cajas()

    # baja lógica: el producto queda con habilitado = 0 (las facturas viejas lo siguen mostrando)
    def eliminar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        ids = [self.datos[fila][0] for fila in seleccion]
        try:
            llamar("stock_baja.php", {"ids": ids})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.labelAviso.config(text="")
        self.cargar_tabla()
        self.limpiar_cajas()

    def limpiar_cajas(self):
        for caja in (self.cajaDesc, self.cajaTipo, self.cajaPrecio, self.cajaCant, self.cajaEstado, self.cajaUbicacion):
            caja.delete(0, tk.END)
        self.cajaProv.limpiar()

    # trae los productos habilitados (LEFT JOIN en ubicación para que aparezcan aunque no tengan)
    def cargar_tabla(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        self.datos = {}
        try:
            registros = llamar("stock_listar.php")
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        for registro in registros:
            fila = tuple("" if v is None else v for v in registro)
            self.datos[self.tabla.insert("", "end", values=fila)] = fila
        # los desplegables de texto ofrecen lo que ya existe (columnas Tipo, Estado y Ubicación)
        self.cajaTipo["values"] = desplegables.valores_distintos(self.datos.values(), 3)
        self.cajaEstado["values"] = desplegables.valores_distintos(self.datos.values(), 6)
        self.cajaUbicacion["values"] = desplegables.valores_distintos(self.datos.values(), 7)
