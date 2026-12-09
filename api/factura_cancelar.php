<?php
// Cancela la factura: da de baja sus detalles, devuelve las unidades al stock y da de baja la factura, todo en una transacción.
require_once "facturas.php";
$id_factura = (int)($entrada["id_factura"] ?? 0);
validar_factura($com, $id_factura);
$com->begin_transaction();
$detalles = filas($com, "SELECT id, id_producto, cantidad FROM detalle_factura WHERE id_factura = ? AND habilitado = 1", [$id_factura]);
foreach ($detalles as $d) {
    ejecutar($com, "UPDATE detalle_factura SET habilitado = 0 WHERE id = ?", [$d[0]]);
    mover_stock($com, (int)$d[1], (int)$d[2]);
}
ejecutar($com, "UPDATE facturas SET habilitado = 0 WHERE id = ?", [$id_factura]);
$com->commit();
responder(["ok" => true]);
