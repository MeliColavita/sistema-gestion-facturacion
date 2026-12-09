<?php
// Cambia un detalle: devuelve el stock viejo, chequea el nuevo y lo descuenta.
// Lo "viejo" se lee de la base (no se confía en lo que muestre la tabla de la ventana).
// Si el stock nuevo no alcanza, fallar() hace rollback y todo queda como estaba.
require_once "facturas.php";
$id_detalle = (int)($entrada["id_detalle"] ?? 0);
$viejo = una_fila($com, "SELECT id_producto, cantidad FROM detalle_factura WHERE id = ? AND habilitado = 1", [$id_detalle]);
if (!$viejo) {
    fallar("El detalle no existe", 404);
}
unset($entrada["valor"]);   // el precio sale siempre del producto, no de lo que mande el cliente
[$id_prod, $cant, $valor, $descuento, $total] = leer_linea($entrada);
$com->begin_transaction();
mover_stock($com, (int)$viejo[0], (int)$viejo[1]);
hay_stock($com, $id_prod, $cant);
ejecutar($com, "UPDATE detalle_factura SET id_producto = ?, cantidad = ?, valor_unidad = ?, descuento = ?, total = ? WHERE id = ?",
    [$id_prod, $cant, $valor, $descuento, $total, $id_detalle]);
mover_stock($com, $id_prod, -$cant);
$com->commit();
responder(["total" => $total, "valor" => $valor]);
