# Sistema de gestión con login y facturación

Proyecto desarrollado en el curso de Python Avanzado para Ciencia de Datos (IPFL, 2026). Parte del módulo de Análisis de ventas está adaptada de material del curso.

Programa hecho en Python (Tkinter) que se conecta a una base MySQL **a través de un servidor PHP**.

## Cómo está armado

```
Programa Python (app/)  ──HTTP (requests)──►  PHP en Apache (api/)  ──mysqli──►  MySQL (base "clientes")
```

- **`app/`**: la parte que ve la persona (ventanas de Tkinter). No conoce la base de datos: solo conoce las direcciones del servidor y les manda los datos en JSON.
- **`api/`**: archivos PHP que reciben los pedidos de Python, ejecutan las consultas en MySQL y devuelven JSON.
- **`sql/`**: el esquema de la base (`schema.sql`) y los datos iniciales (`datos_iniciales.sql`).
- **MySQL**: guarda los datos. Solo el PHP se conecta a ella (las credenciales están en `api/config.php`; en el repositorio hay un valor de ejemplo).

## Qué hace

Al abrirlo aparece un login. Según el rol del usuario se abre un panel con los módulos que puede usar:

| Rol | Módulos |
|---|---|
| Administrador | Empleados, Clientes, Stock, Proveedores, Facturación, Análisis |
| Gerente | Clientes, Stock, Proveedores, Facturación, Análisis |
| Vendedor | Clientes, Stock, Facturación |

- En cada módulo se puede insertar, modificar y eliminar.
- En Facturación se arma una factura con productos, descuentos y total final.
- En Análisis (solo administrador y gerente) se ven las ventas con indicadores, gráficos de barras, línea y torta, y una tabla de detalle.
- Cada producto facturado descuenta stock. Si se modifica o se elimina, el stock se devuelve. Todo el movimiento se hace en una transacción en el servidor: si no alcanza el stock, no queda nada a medias.
- Si un dato está mal (texto en vez de número, stock insuficiente, usuario repetido), el programa avisa en rojo. Los avisos de la base los manda el servidor.
- Si el servidor está apagado, el programa avisa en rojo que no se pudo conectar.
- Una persona puede tener dos roles. Si es así, al ingresar elige con cuál entrar.

## Cómo está la base de datos
![Diagrama de la base de datos](docs/diagrama_er.png)

- Clientes, empleados y proveedores **no son tablas separadas**: todos son filas de `usuarios`.
- La tabla `usuxroles` une a cada persona con sus roles (admin, gerente, vendedor, cliente, proveedor). Por eso una persona puede ser gerente y vendedor, o proveedor y cliente, sin repetir datos.
- Ciudad, código postal, dirección, teléfono y mail se guardan en tablas aparte, y cada dato se guarda una sola vez.
- Los productos tienen su tabla. Su cantidad y estado van en `productoxcantidad`, y su ubicación en `productoxubicaciones`.
- Las facturas están en `facturas` (con empleado, cliente y fecha automática) y sus productos en `detalle_factura`.
- Nada se borra de verdad: al eliminar se pone `habilitado = 0`, así las facturas viejas siguen mostrando sus datos.

## Cómo ponerlo a andar

1. Instalar **XAMPP** y, en el XAMPP Control Panel, encender **Apache** (Start). El MySQL de XAMPP solo hace falta si no hay otro MySQL instalado en la computadora; si ya hay uno usando el puerto 3306, se usa ese.
2. Copiar la carpeta `api` a `C:\xampp\htdocs\comercial\api\`. Tiene que quedar `C:\xampp\htdocs\comercial\api\login.php`.
3. Abrir `api/config.php` y reemplazar el valor de ejemplo (`TU_CONTRASEÑA`) por la contraseña de tu MySQL. Si tu usuario o tu base son otros, también se cambian ahí. Por defecto la base se llama `clientes`.
4. En MySQL Workbench (o phpMyAdmin), correr `sql/schema.sql` (crea la base `clientes`; si ya existía, la borra).
5. Correr `sql/datos_iniciales.sql` (roles, usuarios de prueba y catálogos).
6. Probar el servidor en el navegador: abrir `http://localhost/comercial/api/stock_listar.php`. Si muestra `[]` o una lista de productos, el servidor funciona.
7. Instalar las librerías de Python **en el entorno del proyecto**: `python -m pip install requests pandas matplotlib`
8. Correr `prueba.py`: tiene que decir `CONEXIÓN CORRECTA` y listar las personas.
9. Ejecutar `login.py` (con Apache y MySQL encendidos).
10. Opcional: correr `cargar_datos_prueba.py` **una sola vez** para tener 5 clientes, 5 proveedores, 5 empleados y 5 productos.
11. Opcional: correr `cargar_ventas_prueba.py` para tener 40 facturas repartidas en los últimos 6 meses y ver el Análisis con datos. Cada vez que se corre suma otras 40, así que conviene correrlo una sola vez.

Los pasos 10 y 11 también pasan por el servidor, así que hace falta tener Apache encendido y la carpeta `api` copiada.

Si el servidor web usa otro puerto (por ejemplo 8080), se cambia la dirección en `app/api.py` (`BASE_URL`).

## Usuarios de prueba (contraseña `1234`)

| Usuario | Rol |
|---|---|
| `admin1` | Administrador |
| `gerente1` | Gerente |
| `vendedor1` | Vendedor |
| `gerven1` | Gerente **y** vendedor |

Para probar los dos roles: entrar con **`gerven1`** y elegir con cuál ingresar.

## Archivos

**`app/` (Python)**
- `login.py`: pantalla de ingreso.
- `api.py`: manda los pedidos al servidor PHP (función `llamar`) y avisa si algo falla.
- `permisos.py`: qué módulos ve cada rol.
- `personas.py`: posición de las columnas y validaciones del formulario de clientes, empleados y proveedores.
- `sesion.py`: quién inició sesión y con qué rol.
- `ventana_*.py`: un archivo por módulo (`ventana_analisis.py` es el análisis de ventas con pandas y matplotlib).
- `vista_*.py`: los paneles de cada rol.
- `prueba.py`: prueba rápida de la conexión con el servidor.
- `prueba_facturacion.py`: prueba automática del flujo de facturación (alta, modificación y baja de líneas, y control de stock).
- `cargar_datos_prueba.py` y `cargar_ventas_prueba.py`: cargan datos de prueba a través del servidor.

**`api/` (PHP)**
- `config.php`: conexión a MySQL, respuesta en JSON y manejo de errores.
- `personas.php`, `stock.php`, `facturas.php`: funciones compartidas (la lógica de personas y roles, el movimiento de stock, el cálculo de totales).
- `login.php`: valida usuario y contraseña.
- `personas_listar.php`, `personas_crear.php`, `personas_actualizar.php`, `personas_baja.php`: clientes, empleados y proveedores.
- `stock_listar.php`, `stock_guardar.php`, `stock_modificar.php`, `stock_baja.php`: productos.
- `factura_crear.php`, `factura_detalle_insertar.php`, `factura_detalle_modificar.php`, `factura_detalle_eliminar.php`, `factura_total.php`: facturación.
- `ventas.php`: datos para el análisis.
- `factura_importar.php`: guarda las facturas de prueba con su fecha, sin tocar el stock (lo usa `cargar_ventas_prueba.py`).

**`sql/`**
- `schema.sql`: crea la base `clientes` y todas sus tablas.
- `datos_iniciales.sql`: roles, usuarios de prueba y catálogos.

## Limitaciones

- Las contraseñas se guardan en texto plano y viajan sin cifrar entre Python y el servidor (en un sistema real se encriptan con `password_hash` y se usa HTTPS).
- País y provincia quedan vacíos, porque no están en los formularios.
- El administrador no se crea desde el programa, se asigna por SQL.
- Cada clic en el menú abre una ventana nueva sin cerrar la anterior.
- Hay que tener el servidor (Apache) encendido para que el programa funcione.
