# Módulos que puede ver cada rol. Un rol que no está acá (cliente, proveedor) no puede ingresar.
PERMISOS = {
    "admin": ["Empleados", "Clientes", "Stock", "Proveedores", "Facturación", "Análisis"],
    "gerente": ["Clientes", "Stock", "Proveedores", "Facturación", "Análisis"],
    "vendedor": ["Clientes", "Stock", "Facturación"],
}

# True si el rol puede acceder al módulo
def tiene_permiso(nivel, modulo):
    return modulo in PERMISOS.get(nivel, [])
