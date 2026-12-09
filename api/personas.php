<?php
// Port de personas.py. Todos son filas de "usuarios"; lo que los distingue es su rol en "usuxroles".
// Ninguna función hace commit: lo hace el endpoint que las llama.
require_once "config.php";

const CAMPOS_USUARIO = ["usuario", "contrasena", "nombre", "apellido", "dni", "razon_social", "cuit", "pagina_web", "edad", "departamento"];
const ROLES_VALIDOS = ["admin", "gerente", "vendedor", "cliente", "proveedor"];
// camino de cada dato: [tabla padre, columna que apunta al puente, tabla puente, col. padre, col. valor, catálogo, col. catálogo]
const PUENTE_TELEFONO = ["usuarioxcontactos", "id_telefono", "contactoxtelefonos", "id_contacto", "id_telefono", "telefonos", "telefono"];
const PUENTE_MAIL = ["usuarioxcontactos", "id_mails", "contactoxmails", "id_contacto", "id_mail", "mails", "mail"];
const PUENTE_DIRECCION = ["usuarioxubicaciones", "id_direccion", "ubicacionxdireccion", "id_ubicacion", "id_direccion", "direcciones", "direccion"];

// ----- validaciones (las mismas que tenía personas.py) -----
function es_entero($texto) {
    return ctype_digit(trim((string)$texto));
}

function es_decimal($texto) {
    return preg_match('/^(\d+([.,]\d*)?|[.,]\d+)$/', trim((string)$texto)) === 1;
}

function a_decimal($texto) {
    return (float)str_replace(",", ".", trim((string)$texto));
}

// los campos en blanco se guardan como NULL
function vacio($valor) {
    if ($valor === null || trim((string)$valor) === "") {
        return null;
    }
    return trim((string)$valor);
}

// busca el valor en su catálogo y, si no está, lo crea (cada dato se guarda una sola vez)
// $tabla y $columna vienen siempre del código, nunca del usuario
function obtener_id($com, $tabla, $columna, $valor) {
    $valor = vacio($valor);
    if ($valor === null) {
        return null;
    }
    $fila = una_fila($com, "SELECT id FROM $tabla WHERE $columna = ? LIMIT 1", [$valor]);
    if ($fila) {
        return $fila[0];
    }
    return insertar($com, "INSERT INTO $tabla($columna) VALUES (?)", [$valor]);
}

// devuelve la fila de ubicación o contacto de la persona; la crea si todavía no tiene
function asegurar($com, $id_usuario, $tabla, $puntero) {
    $fila = una_fila($com, "SELECT $puntero FROM usuarios WHERE id = ?", [$id_usuario]);
    $id_fila = $fila[0];
    if ($id_fila === null) {
        $id_fila = insertar($com, "INSERT INTO $tabla(id_usuario) VALUES (?)", [$id_usuario]);
        ejecutar($com, "UPDATE usuarios SET $puntero = ? WHERE id = ?", [$id_fila, $id_usuario]);
    }
    return $id_fila;
}

// guarda un dato (teléfono, mail o dirección) siguiendo su camino: padre -> puente -> catálogo
function guardar_dato($com, $camino, $id_padre, $valor) {
    [$padre, $puntero, $puente, $col_padre, $col_valor, $catalogo, $col_catalogo] = $camino;
    $id_valor = obtener_id($com, $catalogo, $col_catalogo, $valor);
    $fila = una_fila($com, "SELECT $puntero FROM $padre WHERE id = ?", [$id_padre]);
    $id_puente = $fila[0];
    if ($id_puente === null) {
        if ($id_valor === null) {
            return;
        }
        $nuevo = insertar($com, "INSERT INTO $puente($col_padre, $col_valor) VALUES (?, ?)", [$id_padre, $id_valor]);
        ejecutar($com, "UPDATE $padre SET $puntero = ? WHERE id = ?", [$nuevo, $id_padre]);
    } else {
        ejecutar($com, "UPDATE $puente SET $col_valor = ? WHERE id = ?", [$id_valor, $id_puente]);
    }
}

// guarda ciudad y código postal en la localidad de la persona
function guardar_localidad($com, $id_ubicacion, $ciudad, $cp) {
    $id_ciudad = obtener_id($com, "ciudades", "ciudad", $ciudad);
    $id_cp = obtener_id($com, "codigopostales", "cp", $cp);
    $fila = una_fila($com, "SELECT id_localidad FROM usuarioxubicaciones WHERE id = ?", [$id_ubicacion]);
    $id_localidad = $fila[0];
    if ($id_localidad === null) {
        if ($id_ciudad === null && $id_cp === null) {
            return;
        }
        $id_localidad = insertar($com, "INSERT INTO ubicacionxlocalidades(id_ubicacion) VALUES (?)", [$id_ubicacion]);
        ejecutar($com, "UPDATE usuarioxubicaciones SET id_localidad = ? WHERE id = ?", [$id_localidad, $id_ubicacion]);
    }
    ejecutar($com, "UPDATE ubicacionxlocalidades SET id_localidades = ? WHERE id = ?", [$id_ciudad, $id_localidad]);
    $existente = una_fila($com, "SELECT id FROM localidadxciudades WHERE id_localidad = ? LIMIT 1", [$id_localidad]);
    if ($existente) {
        ejecutar($com, "UPDATE localidadxciudades SET id_ciudad = ?, id_cp = ? WHERE id = ?", [$id_ciudad, $id_cp, $existente[0]]);
    } else {
        insertar($com, "INSERT INTO localidadxciudades(id_localidad, id_ciudad, id_cp) VALUES (?, ?, ?)", [$id_localidad, $id_ciudad, $id_cp]);
    }
}

// guarda ubicación y contacto, pero solo los datos que vienen en $datos
function guardar_datos_extra($com, $id_usuario, $datos) {
    $viene = fn($clave) => array_key_exists($clave, $datos);
    if ($viene("ciudad") || $viene("cp") || $viene("direccion")) {
        $id_ubicacion = asegurar($com, $id_usuario, "usuarioxubicaciones", "id_ubicacion");
        if ($viene("ciudad") || $viene("cp")) {
            guardar_localidad($com, $id_ubicacion, $datos["ciudad"] ?? null, $datos["cp"] ?? null);
        }
        if ($viene("direccion")) {
            guardar_dato($com, PUENTE_DIRECCION, $id_ubicacion, $datos["direccion"]);
        }
    }
    if ($viene("telefono") || $viene("mail")) {
        $id_contacto = asegurar($com, $id_usuario, "usuarioxcontactos", "id_contacto");
        if ($viene("telefono")) {
            guardar_dato($com, PUENTE_TELEFONO, $id_contacto, $datos["telefono"]);
        }
        if ($viene("mail")) {
            guardar_dato($com, PUENTE_MAIL, $id_contacto, $datos["mail"]);
        }
    }
}

// da de alta una persona con sus roles y devuelve su id
function crear($com, $datos, $roles) {
    $campos = array_values(array_filter(CAMPOS_USUARIO, fn($c) => array_key_exists($c, $datos)));
    $marcas = implode(", ", array_fill(0, count($campos), "?"));
    $valores = array_map(fn($c) => vacio($datos[$c]), $campos);
    $id_usuario = insertar($com, "INSERT INTO usuarios(" . implode(", ", $campos) . ") VALUES ($marcas)", $valores);
    guardar_datos_extra($com, $id_usuario, $datos);
    foreach ($roles as $rol) {
        asignar_rol($com, $id_usuario, $rol);
    }
    return $id_usuario;
}

// modifica solo los datos que vienen en $datos (el resto de la persona queda igual)
function actualizar($com, $id_usuario, $datos) {
    $campos = array_values(array_filter(CAMPOS_USUARIO, fn($c) => array_key_exists($c, $datos)));
    if ($campos) {
        $asignacion = implode(", ", array_map(fn($c) => "$c = ?", $campos));
        $valores = array_map(fn($c) => vacio($datos[$c]), $campos);
        $valores[] = $id_usuario;
        ejecutar($com, "UPDATE usuarios SET $asignacion WHERE id = ?", $valores);
    }
    guardar_datos_extra($com, $id_usuario, $datos);
}

// le da un rol a la persona (si lo tenía dado de baja, lo vuelve a habilitar)
function asignar_rol($com, $id_usuario, $rol) {
    $fila_rol = una_fila($com, "SELECT id FROM roles WHERE rol = ? LIMIT 1", [$rol]);
    if (!$fila_rol) {
        fallar("El rol no existe");
    }
    $id_rol = $fila_rol[0];
    $fila = una_fila($com, "SELECT id FROM usuxroles WHERE id_usuario = ? AND id_rol = ? LIMIT 1", [$id_usuario, $id_rol]);
    if ($fila) {
        ejecutar($com, "UPDATE usuxroles SET habilitado = 1 WHERE id = ?", [$fila[0]]);
    } else {
        insertar($com, "INSERT INTO usuxroles(id_usuario, id_rol) VALUES (?, ?)", [$id_usuario, $id_rol]);
    }
    ejecutar($com, "UPDATE usuarios SET habilitado = 1 WHERE id = ?", [$id_usuario]);
}

// baja lógica de un rol; si la persona se queda sin roles, se da de baja la persona
function quitar_rol($com, $id_usuario, $rol) {
    ejecutar($com, "UPDATE usuxroles ur JOIN roles r ON ur.id_rol = r.id SET ur.habilitado = 0 WHERE ur.id_usuario = ? AND r.rol = ?", [$id_usuario, $rol]);
    $fila = una_fila($com, "SELECT COUNT(*) FROM usuxroles WHERE id_usuario = ? AND habilitado = 1", [$id_usuario]);
    if ($fila[0] == 0) {
        ejecutar($com, "UPDATE usuarios SET habilitado = 0 WHERE id = ?", [$id_usuario]);
    }
}

// true si la persona tiene ese rol habilitado
function tiene_rol($com, $id_usuario, $rol) {
    $fila = una_fila($com, "SELECT COUNT(*) FROM usuxroles ur JOIN roles r ON ur.id_rol = r.id WHERE ur.id_usuario = ? AND r.rol = ? AND ur.habilitado = 1", [$id_usuario, $rol]);
    return $fila[0] > 0;
}

// true si existe una persona habilitada con ese id
function existe($com, $id_usuario) {
    $fila = una_fila($com, "SELECT COUNT(*) FROM usuarios WHERE id = ? AND habilitado = 1", [$id_usuario]);
    return $fila[0] > 0;
}

// true si otra persona ya usa ese nombre de usuario ($id_propio = la persona que se está modificando)
function usuario_repetido($com, $usuario, $id_propio = 0) {
    $fila = una_fila($com, "SELECT COUNT(*) FROM usuarios WHERE usuario = ? AND id <> ?", [$usuario, $id_propio]);
    return $fila[0] > 0;
}

// devuelve las personas habilitadas que tengan alguno de los roles (columnas en el orden de COLUMNAS de personas.py)
function listar($com, $roles) {
    $marcas = implode(", ", array_fill(0, count($roles), "?"));
    $sql = "SELECT u.id, u.nombre, u.apellido, u.dni, u.razon_social, u.cuit, u.pagina_web, u.edad, u.departamento, u.usuario,
ci.ciudad, cp.cp, di.direccion, te.telefono, ma.mail,
(SELECT CAST(GROUP_CONCAT(r2.rol) AS CHAR) FROM usuxroles ur2 JOIN roles r2 ON ur2.id_rol = r2.id WHERE ur2.id_usuario = u.id AND ur2.habilitado = 1)
FROM usuarios u
LEFT JOIN usuarioxubicaciones ub ON u.id_ubicacion = ub.id
LEFT JOIN ubicacionxlocalidades lo ON ub.id_localidad = lo.id
LEFT JOIN ciudades ci ON lo.id_localidades = ci.id
LEFT JOIN localidadxciudades lc ON lc.id_localidad = lo.id
LEFT JOIN codigopostales cp ON lc.id_cp = cp.id
LEFT JOIN ubicacionxdireccion ud ON ub.id_direccion = ud.id
LEFT JOIN direcciones di ON ud.id_direccion = di.id
LEFT JOIN usuarioxcontactos co ON u.id_contacto = co.id
LEFT JOIN contactoxtelefonos ct ON co.id_telefono = ct.id
LEFT JOIN telefonos te ON ct.id_telefono = te.id
LEFT JOIN contactoxmails cm ON co.id_mails = cm.id
LEFT JOIN mails ma ON cm.id_mail = ma.id
WHERE u.habilitado = 1 AND EXISTS (SELECT 1 FROM usuxroles ur JOIN roles r ON ur.id_rol = r.id
WHERE ur.id_usuario = u.id AND ur.habilitado = 1 AND r.rol IN ($marcas))";
    return filas($com, $sql, $roles);
}

// ----- validaciones de lo que manda Python (el servidor nunca confía en el cliente) -----
// corta con error si algún rol no es uno de los conocidos
function validar_roles($roles) {
    if (!is_array($roles)) {
        fallar("Los roles tienen que ser una lista");
    }
    foreach ($roles as $rol) {
        if (!in_array($rol, ROLES_VALIDOS, true)) {
            fallar("El rol no existe");
        }
    }
}

// chequea edad y usuario repetido; $id_propio = la persona que se está modificando (0 si es un alta)
function validar_persona($com, $datos, $id_propio) {
    $edad = trim((string)($datos["edad"] ?? ""));
    $usuario = trim((string)($datos["usuario"] ?? ""));
    if ($edad !== "" && !es_entero($edad)) {
        fallar("La edad tiene que ser un número entero");
    }
    if ($usuario !== "" && usuario_repetido($com, $usuario, $id_propio)) {
        fallar("Ese usuario ya existe, elegí otro");
    }
}
