import random
from datetime import datetime, timedelta
from api import llamar, ErrorApi
import personas

# Carga 40 facturas de prueba repartidas en los últimos 6 meses, para ver los gráficos del análisis.
# Necesita que ya haya empleados, clientes y productos cargados. NO descuenta stock (son ventas "históricas").
# Python arma las facturas al azar y api/factura_importar.php las guarda con su fecha.
random.seed(1)

# ids de las personas habilitadas que tienen ese rol
def ids_con_rol(rol):
    filas = llamar("personas_listar.php", {"roles": [rol]})
    return sorted(set(fila[personas.ID] for fila in filas))

try:
    empleados = ids_con_rol("vendedor")
    clientes = ids_con_rol("cliente")
    # stock_listar.php devuelve [id, nombre, id_proveedor, tipo, precio, ...]: se usan los productos que tienen precio
    productos = [(fila[0], fila[4]) for fila in llamar("stock_listar.php") if fila[4] is not None]
    if not empleados or not clientes or not productos:
        print("Faltan empleados, clientes o productos. Cargalos primero.")
    else:
        facturas = []
        for numero in range(40):
            fecha = datetime.now() - timedelta(days=random.randint(0, 180), hours=random.randint(0, 10))
            detalles = []
            # cada factura tiene de 1 a 3 productos distintos
            for id_producto, precio in random.sample(productos, min(len(productos), random.randint(1, 3))):
                detalles.append({"id_producto": id_producto, "cantidad": random.randint(1, 4), "valor": precio,
                                 "descuento": random.choice([0, 0, 5, 10])})
            facturas.append({"id_empleado": random.choice(empleados), "id_cliente": random.choice(clientes),
                             "fecha": fecha.strftime("%Y-%m-%d %H:%M:%S"), "detalles": detalles})
        llamar("factura_importar.php", {"facturas": facturas})
        print("Se cargaron 40 facturas de prueba.")
except ErrorApi as error:
    print("ERROR:", error)
