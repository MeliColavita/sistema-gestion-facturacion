<?php
// Funciones compartidas de facturación.
require_once "stock.php";

// corta con error si la factura no existe
function validar_factura($com, $id_factura) {
    if (!una_fila($com, "SELECT id FROM facturas WHERE id = ? AND habilitado = 1", [$id_factura])) {
        fallar("Primero aceptá los datos de la factura");
    }
}

// precio actual del producto, como texto; corta con error si el producto no existe o no tiene precio
function precio_producto($com, $id_producto) {
    $fila = una_fila($com, "SELECT precio FROM productos WHERE id = ?", [$id_producto]);
    if (!$fila) {
        fallar("El Id Producto no existe");
    }
    if ($fila[0] === null) {
        fallar("El producto no tiene precio cargado");
    }
    return (string)round((float)$fila[0], 2);   // el FLOAT de MySQL llega como 12.500000190734863: se redondea
}

// chequea los datos del producto y calcula el total: [id_producto, cantidad, valor, descuento, total]
// si no llega "valor", se usa el precio del producto
function leer_linea($e) {
    $producto = trim((string)($e["id_producto"] ?? ""));
    $cantidad = trim((string)($e["cantidad"] ?? ""));
    $valor = trim((string)($e["valor"] ?? ""));
    $descuento = trim((string)($e["descuento"] ?? ""));
    if ($descuento === "") {
        $descuento = "0";
    }
    if (!es_entero($producto)) {
        fallar("El Id Producto tiene que ser un número");
    }
    if (!es_entero($cantidad) || (int)$cantidad === 0) {
        fallar("La cantidad tiene que ser un número entero mayor a 0");
    }
    if ($valor === "") {
        $valor = precio_producto($GLOBALS["com"], (int)$producto);   // $com viene de config.php, igual que en fallar()
    }
    if (!es_decimal($valor)) {
        fallar("El valor unidad tiene que ser un número");
    }
    if (!es_decimal($descuento) || a_decimal($descuento) > 100) {
        fallar("El descuento tiene que ser un número entre 0 y 100");
    }
    $cantidad = (int)$cantidad;
    $valor = a_decimal($valor);
    $descuento = a_decimal($descuento);
    // el total se calcula acá: así lo que se guarda no depende de lo que mande el cliente
    $total = round(($cantidad * $valor) * ((100 - $descuento) / 100), 2);
    return [(int)$producto, $cantidad, $valor, $descuento, $total];
}
