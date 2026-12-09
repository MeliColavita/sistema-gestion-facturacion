from api import llamar, ErrorApi
import personas

# Prueba de facturación contra el servidor PHP: crea un producto de prueba (10 unidades a $100) y una factura,
# y comprueba que el stock y el estado se muevan bien al insertar, modificar y eliminar productos.
# Al final deja el producto dado de baja; la factura queda en la base sin productos (no aparece en el Análisis).
errores = 0

# muestra OK o FALLÓ y cuenta los fallos
def chequear(descripcion, obtenido, esperado):
    global errores
    if obtenido == esperado:
        print("  OK    ", descripcion)
    else:
        errores += 1
        print("  FALLÓ ", descripcion, "-> esperado:", esperado, "| obtenido:", obtenido)

# cantidad y estado actuales del producto, leídos de la base
def stock_de(id_producto):
    for fila in llamar("stock_listar.php"):
        if str(fila[0]) == str(id_producto):
            return int(fila[5]), fila[6]
    return None, None

# datos de una línea de factura; el valor se manda a propósito en 1 para comprobar que el servidor lo ignora
def linea(id_producto, cantidad, **extra):
    return {"id_producto": str(id_producto), "cantidad": str(cantidad), "valor": "1", "descuento": "0", **extra}

id_producto = None
try:
    empleados = llamar("personas_listar.php", {"roles": ["admin", "gerente", "vendedor"]})
    clientes = llamar("personas_listar.php", {"roles": ["cliente"]})
    if not empleados or not clientes:
        print("Hace falta al menos un empleado y un cliente cargados (cargar_datos_prueba.py los crea)")
        raise SystemExit
    id_producto = llamar("stock_guardar.php", {"nombre": "PRUEBA facturación", "tipo": "prueba", "precio": "100",
                                               "id_proveedor": "", "cantidad": "10", "estado": "", "ubicacion": ""})["id"]
    id_factura = llamar("factura_crear.php", {"empleado": empleados[0][personas.ID], "cliente": clientes[0][personas.ID]})["id"]
    print(f"Producto de prueba {id_producto} (10 unidades, $100) y factura {id_factura}")

    print("1) Insertar 3 unidades")
    l1 = llamar("factura_detalle_insertar.php", {"id_factura": id_factura, **linea(id_producto, 3)})
    chequear("el valor unidad es el precio del producto (se mandó 1)", float(l1["valor"]), 100.0)
    chequear("total de la línea", float(l1["total"]), 300.0)
    chequear("stock", stock_de(id_producto)[0], 7)

    print("2) Modificar esa línea a 5 unidades")
    llamar("factura_detalle_modificar.php", {"id_detalle": l1["id_detalle"], **linea(id_producto, 5)})
    chequear("stock", stock_de(id_producto)[0], 5)

    print("3) Modificar a 20 unidades (no alcanza)")
    try:
        llamar("factura_detalle_modificar.php", {"id_detalle": l1["id_detalle"], **linea(id_producto, 20)})
        chequear("tiene que dar error de stock", "no dio error", "Stock insuficiente")
    except ErrorApi as error:
        chequear("da error de stock insuficiente", "Stock insuficiente" in str(error), True)
    chequear("el stock no se movió", stock_de(id_producto)[0], 5)

    print("4) Insertar otras 5 unidades (se agota)")
    l2 = llamar("factura_detalle_insertar.php", {"id_factura": id_factura, **linea(id_producto, 5)})
    chequear("stock y estado", stock_de(id_producto), (0, "agotado"))

    print("5) Eliminar esa línea")
    llamar("factura_detalle_eliminar.php", {"id_detalle": l2["id_detalle"]})
    chequear("stock y estado", stock_de(id_producto), (5, "disponible"))

    print("6) Eliminar la primera línea")
    llamar("factura_detalle_eliminar.php", {"id_detalle": l1["id_detalle"]})
    chequear("stock", stock_de(id_producto)[0], 10)

    print("7) Insertar 2 unidades y aplicar 10% de descuento general")
    l3 = llamar("factura_detalle_insertar.php", {"id_factura": id_factura, **linea(id_producto, 2)})
    totales = llamar("factura_total.php", {"id_factura": id_factura, "descuento": "10"})
    chequear("subtotal", float(totales["subtotal"]), 200.0)
    chequear("total final", float(totales["total_final"]), 180.0)
    llamar("factura_detalle_eliminar.php", {"id_detalle": l3["id_detalle"]})
    chequear("stock al terminar", stock_de(id_producto)[0], 10)
except ErrorApi as error:
    errores += 1
    print("ERROR:", error)
finally:
    if id_producto:
        llamar("stock_baja.php", {"ids": [id_producto]})   # el producto de prueba queda dado de baja

print("\nTODO BIEN" if errores == 0 else f"\nHAY {errores} PROBLEMA(S)")
