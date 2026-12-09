import requests

# Carpeta api/ dentro del servidor web (en XAMPP: C:\xampp\htdocs\comercial\api\)
BASE_URL = "http://localhost/comercial/api/"

# Error con un mensaje listo para mostrar en el aviso rojo de la ventana
class ErrorApi(Exception):
    pass

# Reemplaza a conexion.py: manda los datos como JSON por POST al PHP y devuelve lo que responde (lista o diccionario).
# Si algo falla (servidor apagado, JSON inválido o {"error": ...} del PHP) lanza ErrorApi
def llamar(endpoint, datos=None):
    try:
        respuesta = requests.post(BASE_URL + endpoint, json=datos or {}, timeout=10)
    except requests.RequestException:
        raise ErrorApi("No se pudo conectar con el servidor (¿está encendido Apache?)")
    try:
        resultado = respuesta.json()
    except ValueError:
        print("RESPUESTA DE", endpoint, ":", repr(respuesta.text))  # para depurar, como hacía el profe
        raise ErrorApi(endpoint + " no devolvió JSON válido (mirá la consola)")
    if isinstance(resultado, dict) and "error" in resultado:
        raise ErrorApi(resultado["error"])
    return resultado
