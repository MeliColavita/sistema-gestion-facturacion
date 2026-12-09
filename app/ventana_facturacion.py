import tkinter as tk
from tkinter import ttk
from ventana_base import crear_menu
from api import llamar, ErrorApi
import sesion
import personas
import desplegables

# Facturas: id_empleado e id_cliente son personas (usuarios). Id Producto apunta a productos.id.
# Cada producto que se agrega descuenta stock; al modificar o eliminar el detalle se devuelve.
# El valor unidad no se escribe: lo toma el servidor del precio del producto.
class VentanaFacturacion(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Formulario facturación")
        self.geometry("1020x700")
        self.id_factura = None  # se completa al aceptar los datos de la factura
        self.precios = {}  # precio de cada producto, para completar el Valor Unidad
        self.stocks = {}  # stock de cada producto, para mostrarlo al elegirlo
        crear_menu(self, ventana_actual="Facturación")
        fuenteTitulo = ("Segoe UI", 10, "bold")
        fuenteTotal = ("Segoe UI", 12, "bold")
        # aviso en rojo (reemplaza a los cuadros de error)
        self.labelAviso = tk.Label(self, text="", fg="red")
        self.labelAviso.grid(row=1, column=0, columnspan=7, sticky="w", padx=10)
        # ---------- Datos de facturación ----------
        tk.Label(self, text="Datos de facturación", font=fuenteTitulo).grid(row=2, column=0, columnspan=4, sticky="w", padx=10, pady=(12, 4))
        tk.Label(self, text="Empleado").grid(row=3, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaEmpleado = desplegables.ComboId(self, width=20)
        self.cajaEmpleado.grid(row=3, column=3, sticky="w", pady=3)
        tk.Label(self, text="Cliente").grid(row=3, column=4, sticky="w", padx=(15, 2), pady=3)
        self.cajaCliente = desplegables.ComboId(self, width=20)
        self.cajaCliente.grid(row=3, column=5, sticky="w", pady=3)
        self.botonAceptar = tk.Button(self, text="Aceptar", command=self.aceptar)
        self.botonAceptar.grid(row=3, column=6, padx=15, pady=3)
        ttk.Separator(self, orient="horizontal").grid(row=4, column=0, columnspan=7, sticky="ew", padx=10, pady=8)
        # ---------- Producto a comprar ----------
        tk.Label(self, text="Producto a comprar", font=fuenteTitulo).grid(row=5, column=0, columnspan=4, sticky="w", padx=10, pady=(0, 4))
        tk.Label(self, text="Producto").grid(row=6, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaProducto = desplegables.ComboId(self, width=22)
        self.cajaProducto.grid(row=6, column=1, sticky="w", pady=3)
        self.cajaProducto.bind("<<ComboboxSelected>>", self.elegir_producto)
        tk.Label(self, text="Cantidad").grid(row=6, column=2, sticky="w", padx=(15, 2), pady=3)
        self.cajaCant = tk.Entry(self, width=10)
        self.cajaCant.grid(row=6, column=3, sticky="w", pady=3)
        tk.Label(self, text="Valor Unidad").grid(row=6, column=4, sticky="w", padx=(15, 2), pady=3)
        self.valor = tk.StringVar()  # se muestra el precio del producto, no se escribe
        self.cajaValor = tk.Entry(self, width=10, textvariable=self.valor, state="readonly")
        self.cajaValor.grid(row=6, column=5, sticky="w", pady=3)
        self.labelStock = tk.Label(self, text="Stock disponible: -")
        self.labelStock.grid(row=6, column=6, sticky="w", padx=10, pady=3)
        tk.Label(self, text="Descuento del producto %").grid(row=7, column=0, sticky="w", padx=(10, 2), pady=3)
        self.cajaDesc = tk.Entry(self, width=10)
        self.cajaDesc.grid(row=7, column=1, sticky="w", pady=3)
        self.botonInsertar = tk.Button(self, text="Insertar producto", command=self.insertar, state="disabled")
        self.botonInsertar.grid(row=7, column=2, columnspan=2, padx=5, pady=3, sticky="w")
        self.botonModificar = tk.Button(self, text="Modificar producto", command=self.modificar, state="disabled")
        self.botonModificar.grid(row=7, column=4, padx=5, pady=3, sticky="w")
        self.botonEliminar = tk.Button(self, text="Eliminar producto", command=self.eliminar, state="disabled")
        self.botonEliminar.grid(row=7, column=5, padx=5, pady=3, sticky="w")
        ttk.Separator(self, orient="horizontal").grid(row=8, column=0, columnspan=7, sticky="ew", padx=10, pady=8)
        # ---------- Resumen de factura ----------
        tk.Label(self, text="Resumen de factura", font=fuenteTitulo).grid(row=9, column=0, columnspan=4, sticky="w", padx=10, pady=(0, 4))
        tk.Label(self, text="Factura:").grid(row=10, column=0, sticky="w", padx=(10, 2), pady=3)
        self.labelFactura = tk.Label(self, text="-")
        self.labelFactura.grid(row=10, column=1, sticky="w", pady=3)
        tk.Label(self, text="Empleado:").grid(row=10, column=2, sticky="w", padx=(15, 2), pady=3)
        self.labelEmpleado = tk.Label(self, text="-")
        self.labelEmpleado.grid(row=10, column=3, sticky="w", pady=3)
        tk.Label(self, text="Cliente:").grid(row=10, column=4, sticky="w", padx=(15, 2), pady=3)
        self.labelCliente = tk.Label(self, text="-")
        self.labelCliente.grid(row=10, column=5, sticky="w", pady=3)
        tk.Label(self, text="Fecha:").grid(row=11, column=0, sticky="w", padx=(10, 2), pady=3)
        self.labelFecha = tk.Label(self, text="-")
        self.labelFecha.grid(row=11, column=1, columnspan=2, sticky="w", pady=3)
        ttk.Separator(self, orient="horizontal").grid(row=12, column=0, columnspan=7, sticky="ew", padx=10, pady=8)
        # ---------- Tabla ----------
        tk.Label(self, text="Tabla de facturación", font=fuenteTitulo).grid(row=13, column=0, columnspan=4, sticky="w", padx=10, pady=(0, 4))
        columnas = ("Producto", "Cantidad", "Valor Unidad $", "Descuento %", "Total $")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", height=6)
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=100)
        self.tabla.column("Producto", width=200)
        self.tabla.grid(row=14, column=0, columnspan=7, padx=10, sticky="ew")
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        ttk.Separator(self, orient="horizontal").grid(row=15, column=0, columnspan=7, sticky="ew", padx=10, pady=8)
        # ---------- Subtotal y total final ----------
        tk.Label(self, text="Subtotal:").grid(row=16, column=0, sticky="w", padx=(10, 2), pady=(2, 12))
        self.labelSub = tk.Label(self, text="$0", font=fuenteTotal)
        self.labelSub.grid(row=16, column=1, sticky="w", pady=(2, 12))
        tk.Label(self, text="Descuento general %").grid(row=16, column=2, sticky="w", padx=(15, 2), pady=(2, 12))
        self.cajaSubDesc = tk.Entry(self, width=8)
        self.cajaSubDesc.grid(row=16, column=3, sticky="w", pady=(2, 12))
        tk.Button(self, text="Aplicar", command=self.aplicarDesc).grid(row=16, column=4, padx=10, pady=(2, 12), sticky="w")
        tk.Label(self, text="Total Final:").grid(row=16, column=5, sticky="e", padx=(15, 2), pady=(2, 12))
        self.labelTotalFin = tk.Label(self, text="$0", font=fuenteTotal, fg="#1a7f37")
        self.labelTotalFin.grid(row=16, column=6, sticky="w", pady=(2, 12))
        self.botonFinalizar = tk.Button(self, text="Finalizar factura", command=self.finalizar, state="disabled")
        self.botonFinalizar.grid(row=17, column=0, columnspan=2, padx=10, pady=(0, 12), sticky="w")
        self.botonCancelar = tk.Button(self, text="Cancelar factura", command=self.cancelar, state="disabled")
        self.botonCancelar.grid(row=17, column=2, columnspan=2, padx=5, pady=(0, 12), sticky="w")
        self.labelOk = tk.Label(self, text="", fg="#1a7f37")
        self.labelOk.grid(row=17, column=4, columnspan=3, sticky="w", pady=(0, 12))
        self.cargar_listas()

    # llena los desplegables de empleado, cliente y producto
    def cargar_listas(self):
        try:
            self.cajaEmpleado.cargar(desplegables.empleados())
            self.cajaCliente.cargar(desplegables.clientes())
            opciones, self.precios, self.stocks = desplegables.productos()
            self.cajaProducto.cargar(opciones)
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        # el empleado es quien inició sesión; el vendedor no puede cambiarlo, admin y gerente sí
        self.cajaEmpleado.elegir(sesion.id_usuario_actual)
        if sesion.nivel_actual == "vendedor":
            self.cajaEmpleado.config(state="disabled")

    # al elegir un producto se completa el valor unidad con su precio (se puede cambiar)
    def elegir_producto(self, event):
        self.valor.set(self.precios.get(self.cajaProducto.obtener_id(), ""))
        self.mostrar_stock()

    # crea la factura (la fecha la pone la base) y muestra sus datos; el cliente debe tener rol cliente
    def aceptar(self):
        empleado = self.cajaEmpleado.obtener_id()
        cliente = self.cajaCliente.obtener_id()
        if not empleado or not cliente:
            self.labelAviso.config(text="Elegí un empleado y un cliente")
            return
        try:
            factura = llamar("factura_crear.php", {"empleado": empleado, "cliente": cliente})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.labelAviso.config(text="")
        self.id_factura = factura["id"]
        # factura nueva: se vacía la tabla y los totales de la anterior
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        self.cajaSubDesc.delete(0, tk.END)
        self.labelSub.config(text="$0")
        self.labelTotalFin.config(text="$0")
        self.labelFactura.config(text=f"{self.id_factura}")
        self.labelEmpleado.config(text=self.cajaEmpleado.get())
        self.labelCliente.config(text=self.cajaCliente.get())
        self.labelFecha.config(text=factura["fecha"])
        self.labelOk.config(text="")
        self.habilitar_botones(True)

    # lee y chequea las cajas del producto; devuelve (id_producto, cantidad, descuento) o None si algo está mal
    def leer_producto(self):
        producto = self.cajaProducto.obtener_id()
        cant = self.cajaCant.get().strip()
        desc = self.cajaDesc.get().strip() or "0"
        if not producto:
            aviso = "Elegí un producto"
        elif not personas.es_entero(cant) or int(cant) == 0:
            aviso = "La cantidad tiene que ser un número entero mayor a 0"
        elif not personas.es_decimal(desc) or personas.a_decimal(desc) > 100:
            aviso = "El descuento tiene que ser un número entre 0 y 100"
        else:
            self.labelAviso.config(text="")
            return (int(producto), int(cant), personas.a_decimal(desc))
        self.labelAviso.config(text=aviso)
        return None

    # lo elegido en las cajas; el precio no se manda: el servidor lo toma del producto, calcula el total y mueve el stock
    def datos_linea(self):
        return {"id_producto": self.cajaProducto.obtener_id(), "cantidad": self.cajaCant.get().strip(),
                "descuento": self.cajaDesc.get().strip() or "0"}

    # agrega un producto a la factura (tabla detalle_factura) y descuenta el stock
    def insertar(self):
        if not self.id_factura:
            self.labelAviso.config(text="Primero aceptá los datos de la factura")
            return
        producto = self.leer_producto()
        if producto is None:
            return
        id_prod, cant, descuento = producto
        try:
            resultado = llamar("factura_detalle_insertar.php", {"id_factura": self.id_factura, **self.datos_linea()})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        # el iid de la fila es el id real en detalle_factura, así modificar y eliminar lo usan directo
        self.tabla.insert("", "end", iid=str(resultado["id_detalle"]), values=(self.cajaProducto.get(), cant, resultado["valor"], descuento, resultado["total"]))
        self.limpiar_cajas()
        self.aplicarDesc()
        self.actualizar_stock()

    # aplica el descuento general y guarda el total final en la factura.
    # También se llama solo después de insertar, modificar o eliminar un producto: así el total guardado nunca queda desactualizado
    def aplicarDesc(self):
        subDesc = self.cajaSubDesc.get().strip() or "0"
        if not self.id_factura:
            self.labelAviso.config(text="Primero aceptá los datos de la factura")
            return
        if not personas.es_decimal(subDesc) or personas.a_decimal(subDesc) > 100:
            self.labelAviso.config(text="El descuento tiene que ser un número entre 0 y 100")
            return
        try:
            resultado = llamar("factura_total.php", {"id_factura": self.id_factura, "descuento": subDesc})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.labelAviso.config(text="")
        # el servidor suma el subtotal desde la base: se muestra ese valor
        self.labelSub.config(text=f"${resultado['subtotal']:.2f}")
        self.labelTotalFin.config(text=f"${resultado['total_final']:.2f}")

    def seleccionar(self, event):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        self.limpiar_cajas()
        self.cajaProducto.elegir(valores[0].split(" - ")[0])
        self.mostrar_stock()
        self.cajaCant.insert(0, valores[1])
        self.valor.set(valores[2])
        self.cajaDesc.insert(0, valores[3])

    # cambia un detalle: devuelve el stock viejo, chequea el nuevo y lo descuenta
    def modificar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        fila = seleccion[0]  # el iid ES el id de detalle_factura
        producto = self.leer_producto()
        if producto is None:
            return
        id_prod, cant, descuento = producto
        try:
            resultado = llamar("factura_detalle_modificar.php", {"id_detalle": int(fila), **self.datos_linea()})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.tabla.item(fila, values=(self.cajaProducto.get(), cant, resultado["valor"], descuento, resultado["total"]))
        self.limpiar_cajas()
        self.aplicarDesc()
        self.actualizar_stock()

    # baja lógica del detalle y devuelve las unidades al stock
    def eliminar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        fila = seleccion[0]
        try:
            llamar("factura_detalle_eliminar.php", {"id_detalle": int(fila)})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.tabla.delete(fila)
        self.limpiar_cajas()
        self.aplicarDesc()
        self.actualizar_stock()

    def limpiar_cajas(self):
        for caja in (self.cajaCant, self.cajaDesc):
            caja.delete(0, tk.END)
        self.valor.set("")
        self.cajaProducto.limpiar()
        self.labelStock.config(text="Stock disponible: -")
    # muestra el stock del producto elegido
    def mostrar_stock(self):
        self.labelStock.config(text="Stock disponible: " + self.stocks.get(self.cajaProducto.obtener_id(), "-"))
    # vuelve a pedir las cantidades a la base (cambian con cada insertar, modificar, eliminar o cancelar)
    def actualizar_stock(self):
        try:
            self.stocks = desplegables.productos()[2]
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.mostrar_stock()
    # con una factura en curso se usan los botones de producto, Finalizar y Cancelar; sin factura, solo Aceptar
    def habilitar_botones(self, en_curso):
        estado = "normal" if en_curso else "disabled"
        for boton in (self.botonInsertar, self.botonModificar, self.botonEliminar, self.botonFinalizar, self.botonCancelar):
            boton.config(state=estado)
        self.botonAceptar.config(state="disabled" if en_curso else "normal")
    # deja la pantalla lista para una factura nueva
    def nueva_factura(self):
        self.id_factura = None
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        self.cajaSubDesc.delete(0, tk.END)
        self.labelSub.config(text="$0")
        self.labelTotalFin.config(text="$0")
        self.labelFactura.config(text="-")
        self.labelEmpleado.config(text="-")
        self.labelCliente.config(text="-")
        self.labelFecha.config(text="-")
        self.limpiar_cajas()
        self.habilitar_botones(False)
    # cierra la factura: chequea que tenga productos, aplica el descuento general y deja la pantalla lista para otra
    def finalizar(self):
        if not self.tabla.get_children():
            self.labelAviso.config(text="Agregá al menos un producto antes de finalizar")
            return
        self.aplicarDesc()
        if self.labelAviso.cget("text"):
            return
        self.labelOk.config(text=f"Factura {self.id_factura} guardada. Total {self.labelTotalFin.cget('text')}")
        self.nueva_factura()
    # da de baja la factura y devuelve el stock de todos sus productos
    def cancelar(self):
        try:
            llamar("factura_cancelar.php", {"id_factura": self.id_factura})
        except ErrorApi as error:
            self.labelAviso.config(text=str(error))
            return
        self.labelAviso.config(text="")
        self.labelOk.config(text=f"Factura {self.id_factura} cancelada")
        self.nueva_factura()
        self.actualizar_stock()
    # al cerrar la ventana (X, cambio de módulo o cerrar sesión): una factura sin productos se cancela sola; con productos queda guardada
    def destroy(self):
        id_factura = self.id_factura
        if id_factura and self.tabla.get_children():
            id_factura = None
        self.id_factura = None
        super().destroy()
        if id_factura:
            llamar("factura_cancelar.php", {"id_factura": id_factura})
