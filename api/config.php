<?php
// Conexión y funciones comunes. Todos los endpoints empiezan con: require_once "config.php";
ini_set("display_errors", "0");   // un error de PHP en HTML rompería el JSON que espera Python
header("Content-Type: application/json; charset=utf-8");
mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);   // los errores de MySQL lanzan excepciones

// manda la respuesta en JSON y corta la ejecución
function responder($datos, $codigo = 200) {
    http_response_code($codigo);
    $json = json_encode($datos, JSON_UNESCAPED_UNICODE);
    if ($json === false) {
        http_response_code(500);
        $json = json_encode(["error" => "No se pudo armar la respuesta: " . json_last_error_msg()]);
    }
    echo $json;
    exit;
}

// responde {"error": "..."}; si había una transacción abierta se deshace (equivale al rollback de Python)
function fallar($mensaje, $codigo = 400) {
    if (isset($GLOBALS["com"])) {
        try { $GLOBALS["com"]->rollback(); } catch (Throwable $e) {}
    }
    responder(["error" => $mensaje], $codigo);
}

// cualquier error inesperado (SQL, conexión) sale también como JSON
set_exception_handler(function ($e) {
    fallar("Error del servidor: " . $e->getMessage(), 500);
});

$com = new mysqli("127.0.0.1", "root", "TU_CONTRASENA", "clientes", 3306);
$com->set_charset("utf8mb4");

// Python manda los datos como JSON en el cuerpo del POST
$entrada = json_decode(file_get_contents("php://input"), true);
if (!is_array($entrada)) {
    $entrada = [];
}

// ----- ayudas para consultas preparadas (evitan la inyección SQL) -----
// prepara y ejecuta; los parámetros van separados del SQL
function ejecutar($com, $sql, $params = []) {
    $stmt = $com->prepare($sql);
    if ($params) {
        $stmt->bind_param(str_repeat("s", count($params)), ...$params);
    }
    $stmt->execute();
    return $stmt;
}

// todas las filas de un SELECT, como listas (en el mismo orden que las columnas)
function filas($com, $sql, $params = []) {
    return ejecutar($com, $sql, $params)->get_result()->fetch_all(MYSQLI_NUM);
}

// primera fila de un SELECT, o null si no hay
function una_fila($com, $sql, $params = []) {
    $resultado = filas($com, $sql, $params);
    return $resultado[0] ?? null;
}

// ejecuta un INSERT y devuelve el id nuevo (equivale a cursor.lastrowid)
function insertar($com, $sql, $params = []) {
    return ejecutar($com, $sql, $params)->insert_id;
}
