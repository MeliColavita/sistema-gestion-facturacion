<?php
// Agrega un producto a la factura (detalle_factura) y descuenta el stock, todo en una transacción.
// El valor unidad es el precio del producto.
require_once "facturas.php";
$id_factura = (int)($entrada["id_factura"] ?? 0);
validar_factura($com, $id_factura);
unset($entrada["valor"]);   // el precio sale siempre del producto, no de lo que mande el cliente
[$id_prod, $cant, $valor, $descuento, $total] = leer_linea($entrada);
$com->begin_transaction();
hay_stock($com, $id_prod, $cant);
$id_detalle = insertar($com, "INSERT INTO detalle_factura(id_factura, id_producto, cantidad, valor_unidad, descuento, total) VALUES (?, ?, ?, ?, ?, ?)",
    [$id_factura, $id_prod, $cant, $valor, $descuento, $total]);
mover_stock($com, $id_prod, -$cant);
$com->commit();
responder(["id_detalle" => $id_detalle, "total" => $total, "valor" => $valor]);
