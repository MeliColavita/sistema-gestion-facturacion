<?php
// Aplica el descuento general y guarda el total final en la factura.
// El subtotal se suma desde detalle_factura, así siempre coincide con lo guardado.
require_once "facturas.php";
$id_factura = (int)($entrada["id_factura"] ?? 0);
$descuento = trim((string)($entrada["descuento"] ?? ""));
if ($descuento === "") {
    $descuento = "0";
}
validar_factura($com, $id_factura);
if (!es_decimal($descuento) || a_decimal($descuento) > 100) {
    fallar("El descuento tiene que ser un número entre 0 y 100");
}
$fila = una_fila($com, "SELECT COALESCE(SUM(total), 0) FROM detalle_factura WHERE id_factura = ? AND habilitado = 1", [$id_factura]);
$subtotal = round((float)$fila[0], 2);
$total_final = round($subtotal * ((100 - a_decimal($descuento)) / 100), 2);
ejecutar($com, "UPDATE facturas SET total_final = ? WHERE id = ?", [$total_final, $id_factura]);
responder(["subtotal" => $subtotal, "total_final" => $total_final]);
