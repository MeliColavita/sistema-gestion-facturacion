<?php
// Baja lógica del detalle y devuelve las unidades al stock.
require_once "facturas.php";
$id_detalle = (int)($entrada["id_detalle"] ?? 0);
$viejo = una_fila($com, "SELECT id_producto, cantidad FROM detalle_factura WHERE id = ? AND habilitado = 1", [$id_detalle]);
if (!$viejo) {
    fallar("El detalle no existe", 404);
}
$com->begin_transaction();
ejecutar($com, "UPDATE detalle_factura SET habilitado = 0 WHERE id = ?", [$id_detalle]);
mover_stock($com, (int)$viejo[0], (int)$viejo[1]);
$com->commit();
responder(["ok" => true]);
