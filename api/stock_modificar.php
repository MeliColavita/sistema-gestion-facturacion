<?php
// Modifica datos fijos, cantidad/estado y ubicación del producto elegido.
require_once "stock.php";
$id_producto = (int)($entrada["id"] ?? 0);
if (leer_stock($com, $id_producto) === null) {
    fallar("El producto no existe", 404);
}
$p = datos_producto($com, $entrada);
$com->begin_transaction();
$id_estado = obtener_id($com, "estados", "estado", $p["estado"]);
$id_ubicacion = obtener_id($com, "ubicaciones", "ubicacion", $p["ubicacion"]);
ejecutar($com, "UPDATE productos SET nombre = ?, tipo = ?, precio = ?, id_proveedor = ? WHERE id = ?",
    [$p["nombre"], $p["tipo"], $p["precio"], $p["id_proveedor"], $id_producto]);
ejecutar($com, "UPDATE productoxcantidad SET id_estado = ?, cantidad = ? WHERE id_producto = ?",
    [$id_estado, $p["cantidad"], $id_producto]);
// si el producto no tenía ubicación cargada, la creo
$existente = una_fila($com, "SELECT id FROM productoxubicaciones WHERE id_producto = ? LIMIT 1", [$id_producto]);
if ($existente) {
    ejecutar($com, "UPDATE productoxubicaciones SET id_ubicacion = ? WHERE id = ?", [$id_ubicacion, $existente[0]]);
} else {
    $nueva = insertar($com, "INSERT INTO productoxubicaciones(id_producto, id_ubicacion) VALUES (?, ?)", [$id_producto, $id_ubicacion]);
    ejecutar($com, "UPDATE productos SET id_ubicacion = ? WHERE id = ?", [$nueva, $id_producto]);
}
$com->commit();
responder(["ok" => true]);
