<?php
// Alta de producto:
//   1) busco/creo estado y ubicación en sus catálogos
//   2) inserto el producto con id_cantidad e id_ubicacion vacíos
//   3) inserto productoxcantidad y productoxubicaciones
//   4) completo productos.id_cantidad / id_ubicacion con esos ids
require_once "stock.php";
$p = datos_producto($com, $entrada);
$com->begin_transaction();
$id_estado = obtener_id($com, "estados", "estado", $p["estado"]);
$id_ubicacion = obtener_id($com, "ubicaciones", "ubicacion", $p["ubicacion"]);
$id_producto = insertar($com, "INSERT INTO productos(nombre, tipo, precio, id_proveedor) VALUES (?, ?, ?, ?)",
    [$p["nombre"], $p["tipo"], $p["precio"], $p["id_proveedor"]]);
$id_cantidad = insertar($com, "INSERT INTO productoxcantidad(id_producto, id_estado, cantidad) VALUES (?, ?, ?)",
    [$id_producto, $id_estado, $p["cantidad"]]);
$id_prod_ubic = insertar($com, "INSERT INTO productoxubicaciones(id_producto, id_ubicacion) VALUES (?, ?)", [$id_producto, $id_ubicacion]);
ejecutar($com, "UPDATE productos SET id_cantidad = ?, id_ubicacion = ? WHERE id = ?", [$id_cantidad, $id_prod_ubic, $id_producto]);
$com->commit();
responder(["id" => $id_producto]);
