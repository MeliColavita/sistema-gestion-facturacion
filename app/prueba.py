from api import llamar, ErrorApi
import personas

# Prueba rápida de la conexión con el servidor PHP: lista las personas
try:
    filas = llamar("personas_listar.php", {"roles": ["admin", "gerente", "vendedor", "cliente", "proveedor"]})
    print("CONEXIÓN CORRECTA")
    for fila in filas:
        print(fila[personas.ID], fila[personas.USUARIO], fila[personas.NOMBRE], fila[personas.APELLIDO])
except ErrorApi as error:
    print("ERROR:", error)
