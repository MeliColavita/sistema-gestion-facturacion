import tkinter as tk
from tkinter import ttk
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from ventana_base import crear_menu
from api import llamar, ErrorApi

# Análisis de ventas (adaptado del profe): pide las ventas a api/ventas.php y las muestra con pandas y matplotlib.
class VentanaAnalisis(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Análisis de ventas")
        self.geometry("1200x820")
        self.minsize(950, 650)
        crear_menu(self, ventana_actual="Análisis")
        self.columnconfigure(5, weight=1)
        self.rowconfigure(2, weight=1)
        # aviso en rojo (reemplaza a los cuadros de error)
        self.labelAviso = tk.Label(self, text="", fg="red")
        self.labelAviso.grid(row=1, column=0, columnspan=6, sticky="w", padx=10)
        # el menú usa grid, así que todo lo del profe (que usa pack) va adentro de un Frame: no se pueden mezclar en el mismo contenedor
        contenedor = tk.Frame(self)
        contenedor.grid(row=2, column=0, columnspan=6, sticky="nsew")
        # ---------- Título y botón ----------
        superior = tk.Frame(contenedor)
        superior.pack(fill="x", padx=10, pady=8)
        tk.Label(superior, text="ANÁLISIS DE VENTAS", font=("Arial", 18, "bold")).pack(side="left")
        tk.Button(superior, text="Actualizar análisis", command=self.cargar_datos).pack(side="right")
        # ---------- Tarjetas con los indicadores ----------
        estadisticas = tk.Frame(contenedor)
        estadisticas.pack(fill="x", padx=10, pady=5)
        self.indicadores = {}
        for i, nombre in enumerate(("Facturación total", "Operaciones", "Unidades vendidas", "Ticket promedio")):
            tarjeta = tk.LabelFrame(estadisticas, text=nombre, padx=12, pady=8)
            tarjeta.grid(row=0, column=i, sticky="nsew", padx=5)
            etiqueta = tk.Label(tarjeta, text="-", font=("Arial", 15, "bold"))
            etiqueta.pack()
            self.indicadores[nombre] = etiqueta
            estadisticas.columnconfigure(i, weight=1)
        # ---------- Gráficos: una figura con tres sectores ----------
        self.figura = Figure(figsize=(12, 4.2), dpi=90)
        self.grafico_barras = self.figura.add_subplot(131)
        self.grafico_lineas = self.figura.add_subplot(132)
        self.grafico_torta = self.figura.add_subplot(133)
        self.canvas = FigureCanvasTkAgg(self.figura, master=contenedor)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)
        # ---------- Tabla de detalle ----------
        frame_tabla = tk.LabelFrame(contenedor, text="Detalle de ventas", padx=8, pady=8)
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)
        columnas = ("Factura", "Producto", "Tipo", "Valor unidad", "Cantidad", "Fecha", "Total")
        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=8)
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=120, anchor="center")
        scroll = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.cargar_datos()

    # trae las ventas de la base y arma el DataFrame de pandas (una fila por producto facturado)
    def cargar_datos(self):
        # ventas.php devuelve una fila por producto facturado (detalle + factura + producto)
        try:
            registros = llamar("ventas.php")
        except ErrorApi as error:
            self.limpiar()
            self.labelAviso.config(text=str(error))
            return
        if not registros:
            self.limpiar()
            self.labelAviso.config(text="Todavía no hay ventas para analizar")
            return
        self.labelAviso.config(text="")
        self.df = pd.DataFrame(registros, columns=["id_factura", "producto", "tipo", "valor_unidad", "cantidad", "fecha", "total"])
        # el servidor manda los números como texto: se pasan a número para poder sumar y promediar
        for columna in ("id_factura", "valor_unidad", "cantidad", "total"):
            self.df[columna] = pd.to_numeric(self.df[columna])
        # los productos sin tipo se agrupan juntos
        self.df["tipo"] = self.df["tipo"].replace("", "Sin tipo").fillna("Sin tipo")
        self.df["fecha"] = pd.to_datetime(self.df["fecha"])
        self.mostrar_estadisticas()
        self.mostrar_graficos()
        self.mostrar_tabla()

    # deja todo vacío cuando no hay ventas
    def limpiar(self):
        for etiqueta in self.indicadores.values():
            etiqueta.config(text="-")
        for grafico in (self.grafico_barras, self.grafico_lineas, self.grafico_torta):
            grafico.clear()
        self.canvas.draw()
        self.tabla.delete(*self.tabla.get_children())
        self.title("Análisis de ventas")

    # las cuatro tarjetas de arriba
    def mostrar_estadisticas(self):
        total = self.df["total"].sum()
        operaciones = self.df["id_factura"].nunique()  # una operación = una factura (puede tener varios productos)
        unidades = self.df["cantidad"].sum()
        ticket = total / operaciones
        valores = {"Facturación total": f"$ {total:,.2f}", "Operaciones": f"{operaciones:,}",
                   "Unidades vendidas": f"{unidades:,.0f}", "Ticket promedio": f"$ {ticket:,.2f}"}
        for nombre, valor in valores.items():
            self.indicadores[nombre].config(text=valor)
        # el título de la ventana muestra el producto más vendido y el tipo que más factura
        producto = self.df.groupby("producto")["cantidad"].sum().idxmax()
        tipo = self.df.groupby("tipo")["total"].sum().idxmax()
        self.title(f"Análisis de ventas | Más vendido: {producto} | Mayor facturación: {tipo}")

    # barras por producto, línea por mes y torta por tipo
    def mostrar_graficos(self):
        self.grafico_barras.clear()
        self.grafico_lineas.clear()
        self.grafico_torta.clear()
        productos = self.df.groupby("producto")["total"].sum().sort_values(ascending=False)
        productos.plot.bar(ax=self.grafico_barras)
        self.grafico_barras.set_title("Facturación por producto")
        self.grafico_barras.set_ylabel("Facturación ($)")
        self.grafico_barras.set_xlabel("")
        self.grafico_barras.tick_params(axis="x", labelrotation=45, labelsize=8)
        self.grafico_barras.grid(axis="y", alpha=0.3)
        # se agrega una columna "mes" (por ejemplo 2026-10) para sumar por mes
        mensual = self.df.copy()
        mensual["mes"] = mensual["fecha"].dt.to_period("M").astype(str)
        mensual = mensual.groupby("mes")["total"].sum().sort_index()
        self.grafico_lineas.plot(mensual.index, mensual.values, marker="o")
        self.grafico_lineas.set_title("Evolución mensual")
        self.grafico_lineas.set_ylabel("Facturación ($)")
        self.grafico_lineas.tick_params(axis="x", labelrotation=45, labelsize=8)
        self.grafico_lineas.grid(alpha=0.3)
        tipos = self.df.groupby("tipo")["total"].sum()
        tipos = tipos[tipos > 0]
        self.grafico_torta.set_title("Facturación por tipo")
        if not tipos.empty:
            self.grafico_torta.pie(tipos.values, labels=tipos.index, autopct="%1.1f%%", startangle=90)
        self.figura.tight_layout()
        self.canvas.draw()

    # llena la tabla de abajo
    def mostrar_tabla(self):
        self.tabla.delete(*self.tabla.get_children())
        for _, fila in self.df.iterrows():
            self.tabla.insert("", "end", values=(fila["id_factura"], fila["producto"], fila["tipo"], f'{fila["valor_unidad"]:,.2f}',
                                                 fila["cantidad"], fila["fecha"].strftime("%d/%m/%Y"), f'{fila["total"]:,.2f}'))
