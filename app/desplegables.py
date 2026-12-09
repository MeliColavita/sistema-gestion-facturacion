from tkinter import ttk
from api import llamar
import personas

# Desplegable de solo lectura: muestra un texto ("5 - Pérez S.A.") y devuelve el id de lo elegido
class ComboId(ttk.Combobox):
    def __init__(self, parent, width=18):
        super().__init__(parent, state="readonly", width=width)
        self.textos = {}  # id (como texto) -> lo que se muestra

    # opciones: lista de (id, texto)
    def cargar(self, opciones):
        self.textos = {str(id_): texto for id_, texto in opciones}
        self["values"] = list(self.textos.values())

    # id de lo elegido, o "" si no hay nada elegido
    def obtener_id(self):
        elegido = self.get()
        for id_, texto in self.textos.items():
            if texto == elegido:
                return id_
        return ""

    # deja elegido ese id. Si ya no está en la lista (por ejemplo, un proveedor dado de baja) lo muestra igual,
    # así al modificar no se pierde el dato en silencio: el servidor avisa
    def elegir(self, id_):
        id_ = "" if id_ is None else str(id_)
        if id_ and id_ not in self.textos:
            self.textos[id_] = f"{id_} - (dado de baja)"
        self.set(self.textos.get(id_, ""))

    def limpiar(self):
        self.set("")

# ----- listas que piden datos al servidor (lanzan ErrorApi si falla) -----
# texto de una persona: razón social, o nombre y apellido, o usuario
def _texto_persona(fila):
    nombre = fila[personas.RAZON] or " ".join(p for p in (fila[personas.NOMBRE], fila[personas.APELLIDO]) if p) or fila[personas.USUARIO] or ""
    return f"{fila[personas.ID]} - {nombre}"

def _personas(roles):
    filas = llamar("personas_listar.php", {"roles": roles})
    return [(fila[personas.ID], _texto_persona(fila)) for fila in filas]

def proveedores():
    return _personas(["proveedor"])

def clientes():
    return _personas(["cliente"])

# quien factura puede ser cualquier persona con acceso al sistema
def empleados():
    return _personas(["admin", "gerente", "vendedor"])

# productos habilitados: devuelve (opciones, precios), con precios = {id: precio como texto}
def productos():
    filas = llamar("stock_listar.php")
    opciones = [(fila[0], f"{fila[0]} - {fila[1]}") for fila in filas]
    precios = {str(fila[0]): "" if fila[4] is None else str(fila[4]) for fila in filas}
    # cantidad disponible de cada producto
    stocks = {str(fila[0]): "0" if fila[5] is None else str(fila[5]) for fila in filas}
    return opciones, precios, stocks

# valores distintos de una columna, para los desplegables editables (se elige uno que ya existe o se escribe uno nuevo)
def valores_distintos(filas, posicion):
    return sorted({str(fila[posicion]) for fila in filas if fila[posicion] not in (None, "")})
