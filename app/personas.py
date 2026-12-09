# Lo que comparten las ventanas de clientes, empleados y proveedores en el lado de Python.
# La lógica de la base (crear, actualizar, roles, listar) pasó a api/personas.php.

# Posición de cada dato en las filas que devuelve personas_listar.php
ID, NOMBRE, APELLIDO, DNI, RAZON, CUIT, WEB, EDAD, DEPTO, USUARIO, CIUDAD, CP, DIRECCION, TELEFONO, MAIL, ROLES = range(16)
COLUMNAS = ("Id", "Nombre", "Apellido", "DNI", "Razón Social", "CUIT", "Página web", "Edad", "Departamento", "Usuario", "Ciudad", "Código Postal", "Dirección", "Teléfono", "Email", "Roles")

# ----- validaciones del formulario (devuelven True/False, sin try/except) -----
# el servidor las vuelve a hacer: acá sirven para avisar rápido sin hacer la consulta
# True si el texto es un número entero positivo (solo dígitos)
def es_entero(texto):
    return str(texto).strip().isdigit()

# True si el texto es un número con decimales (acepta coma o punto)
def es_decimal(texto):
    return str(texto).strip().replace(",", ".", 1).replace(".", "", 1).isdigit()

# pasa el texto a número con decimales (acepta coma). Usar solo si es_decimal dio True
def a_decimal(texto):
    return float(str(texto).strip().replace(",", "."))
