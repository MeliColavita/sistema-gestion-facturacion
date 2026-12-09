from api import llamar, ErrorApi
import personas

# Carga 5 clientes, 5 proveedores, 5 empleados y 5 productos de prueba (a través del servidor PHP).
# Los empleados nuevos entran al sistema con clave 1234.

# alta de una persona con sus roles: devuelve su id (lo hace api/personas_crear.php)
def crear_persona(datos, roles):
    return llamar("personas_crear.php", {"datos": datos, "roles": roles})["id"]

# alta de un producto: igual que en la ventana de Stock (lo hace api/stock_guardar.php)
def crear_producto(nombre, tipo, precio, id_prov, cantidad, estado, ubicacion):
    llamar("stock_guardar.php", {"nombre": nombre, "tipo": tipo, "precio": str(precio), "id_proveedor": str(id_prov),
                                 "cantidad": str(cantidad), "estado": estado, "ubicacion": ubicacion})

# todos los datos de prueba
def cargar():
    # ---------- 5 clientes (el primero y el tercero tienen ceros a la izquierda para probar) ----------
    clientes = [
        {"nombre": "Lucía", "apellido": "Gómez", "dni": "01234567", "ciudad": "Rosario", "cp": "2000", "telefono": "0341456789", "mail": "lucia.gomez@mail.com"},
        {"nombre": "Martín", "apellido": "Díaz", "dni": "27456123", "ciudad": "Córdoba", "cp": "5000", "telefono": "3514567890", "mail": "martin.diaz@mail.com"},
        {"nombre": "Sofía", "apellido": "Ramírez", "dni": "05678901", "ciudad": "Mendoza", "cp": "5500", "telefono": "0261567890", "mail": "sofia.ramirez@mail.com"},
        {"nombre": "Diego", "apellido": "Torres", "dni": "31222333", "ciudad": "La Plata", "cp": "1900", "telefono": "2214567891", "mail": "diego.torres@mail.com"},
        {"nombre": "Valentina", "apellido": "Ruiz", "dni": "35444555", "ciudad": "Bahía Blanca", "cp": "8000", "telefono": "2914567892", "mail": "valentina.ruiz@mail.com"},
    ]
    for cliente in clientes:
        crear_persona(cliente, ["cliente"])
    # ---------- 5 proveedores (los dos últimos también compran) ----------
    proveedores = [
        {"nombre": "TecnoSur", "razon_social": "TecnoSur SA", "cuit": "30-71111111-1", "pagina_web": "www.tecnosur.com", "ciudad": "Buenos Aires", "cp": "1000", "telefono": "01143210001", "mail": "ventas@tecnosur.com"},
        {"nombre": "Compu Mayorista", "razon_social": "Compu Mayorista SRL", "cuit": "30-72222222-2", "pagina_web": "www.compumayorista.com", "ciudad": "Rosario", "cp": "2000", "telefono": "03414320002", "mail": "info@compumayorista.com"},
        {"nombre": "Importadora Norte", "razon_social": "Importadora Norte SA", "cuit": "30-73333333-3", "pagina_web": "www.impnorte.com", "ciudad": "Tucumán", "cp": "4000", "telefono": "03814320003", "mail": "contacto@impnorte.com"},
        {"nombre": "Insumos del Plata", "razon_social": "Insumos del Plata SRL", "cuit": "30-74444444-4", "pagina_web": "www.insumosplata.com", "ciudad": "La Plata", "cp": "1900", "telefono": "02214320004", "mail": "ventas@insumosplata.com"},
        {"nombre": "Distribuidora Andina", "razon_social": "Distribuidora Andina SA", "cuit": "30-75555555-5", "pagina_web": "www.dandina.com", "ciudad": "Mendoza", "cp": "5500", "telefono": "02614320005", "mail": "info@dandina.com"},
    ]
    ids_prov = []
    for numero, proveedor in enumerate(proveedores):
        roles = ["proveedor", "cliente"] if numero >= 3 else ["proveedor"]
        ids_prov.append(crear_persona(proveedor, roles))
    # ---------- 5 empleados (3 vendedores y 2 gerentes) ----------
    empleados = [
        ({"nombre": "Carlos", "apellido": "Pereyra", "dni": "30555666", "telefono": "2234560001", "mail": "carlos.pereyra@empresa.com", "direccion": "Calle 10 123", "edad": "34", "departamento": "Ventas", "usuario": "vendedor2", "contrasena": "1234"}, ["vendedor"]),
        ({"nombre": "Ana", "apellido": "Suárez", "dni": "02888999", "telefono": "0223456002", "mail": "ana.suarez@empresa.com", "direccion": "Calle 20 456", "edad": "28", "departamento": "Ventas", "usuario": "vendedor3", "contrasena": "1234"}, ["vendedor"]),
        ({"nombre": "Pablo", "apellido": "Molina", "dni": "33666777", "telefono": "2234560003", "mail": "pablo.molina@empresa.com", "direccion": "Calle 30 789", "edad": "41", "departamento": "Ventas", "usuario": "vendedor4", "contrasena": "1234"}, ["vendedor"]),
        ({"nombre": "Laura", "apellido": "Benítez", "dni": "29777888", "telefono": "2234560004", "mail": "laura.benitez@empresa.com", "direccion": "Calle 40 321", "edad": "45", "departamento": "Gerencia", "usuario": "gerente2", "contrasena": "1234"}, ["gerente"]),
        ({"nombre": "Julián", "apellido": "Acosta", "dni": "28999000", "telefono": "2234560005", "mail": "julian.acosta@empresa.com", "direccion": "Calle 50 654", "edad": "38", "departamento": "Gerencia", "usuario": "gerente3", "contrasena": "1234"}, ["gerente", "vendedor"]),
    ]
    for datos, roles in empleados:
        crear_persona(datos, roles)
    # ---------- 5 productos (uno agotado y uno con poco stock para probar la facturación) ----------
    crear_producto("Mouse inalámbrico", "Periférico", 8500, ids_prov[0], 25, "disponible", "Salón de ventas")
    crear_producto("Monitor 24 pulgadas", "Pantalla", 120000, ids_prov[1], 8, "disponible", "Depósito")
    crear_producto("Auriculares gamer", "Periférico", 22000, ids_prov[2], 3, "disponible", "Salón de ventas")
    crear_producto("Notebook 15 pulgadas", "Computadora", 650000, ids_prov[3], 5, "disponible", "Depósito")
    crear_producto("Silla de oficina", "Mueble", 95000, ids_prov[4], 0, "agotado", "Depósito")

try:
    # si ya está cargado el primer empleado de prueba, no se vuelve a cargar
    empleados_actuales = llamar("personas_listar.php", {"roles": ["vendedor", "gerente"]})
    if any(fila[personas.USUARIO] == "vendedor2" for fila in empleados_actuales):
        print("Los datos de prueba ya estaban cargados. No se hizo nada.")
    else:
        cargar()
        print("Datos de prueba cargados: 5 clientes, 5 proveedores, 5 empleados y 5 productos.")
except ErrorApi as error:
    print("ERROR:", error)
