<?php
// Funciones compartidas de stock (las usan los endpoints de stock y de facturación).
require_once "config.php";
require_once "personas.php";

// devuelve [cantidad, habilitado] del producto, o null si el producto no existe
function leer_stock($com, $id_producto) {
    return una_fila($com, "SELECT COALESCE(pxc.cantidad, 0), p.habilitado FROM productos p JOIN productoxcantidad pxc ON p.id_cantidad = pxc.id WHERE p.id = ?", [$id_producto]);
}

// corta con error si el producto no existe o no alcanza la cantidad
function hay_stock($com, $id_producto, $cant) {
    $fila = leer_stock($com, $id_producto);
    if ($fila === null || $fila[1] == 0) {
        fallar("El Id Producto no existe");
    }
    if ($fila[0] < $cant) {
        fallar("Stock insuficiente: quedan " . $fila[0] . " unidades");
    }
}

// suma unidades al stock (o las resta si es negativo) y actualiza el estado: agotado / disponible
function mover_stock($com, $id_producto, $unidades) {
    $fila = leer_stock($com, $id_producto);
    if ($fila === null) {
        return;
    }
    $antes = (int)$fila[0];
    $despues = $antes + $unidades;
    ejecutar($com, "UPDATE productoxcantidad pxc JOIN productos p ON p.id_cantidad = pxc.id SET pxc.cantidad = ? WHERE p.id = ?", [$despues, $id_producto]);
    $id_estado = null;
    if ($despues === 0) {
        $id_estado = obtener_id($com, "estados", "estado", "agotado");
    } elseif ($antes === 0) {
        $id_estado = obtener_id($com, "estados", "estado", "disponible");
    }
    if ($id_estado) {
        ejecutar($com, "UPDATE productoxcantidad pxc JOIN productos p ON p.id_cantidad = pxc.id SET pxc.id_estado = ? WHERE p.id = ?", [$id_estado, $id_producto]);
    }
}

// chequea los datos del formulario de producto y los devuelve ya convertidos
function datos_producto($com, $p) {
    $nombre = trim((string)($p["nombre"] ?? ""));
    $id_prov = trim((string)($p["id_proveedor"] ?? ""));
    $precio = trim((string)($p["precio"] ?? ""));
    $cantidad = trim((string)($p["cantidad"] ?? ""));
    if ($nombre === "") {
        fallar("Falta el nombre del producto");
    }
    if ($id_prov !== "" && !es_entero($id_prov)) {
        fallar("El Id Proveedor tiene que ser un número");
    }
    if ($id_prov !== "" && !tiene_rol($com, (int)$id_prov, "proveedor")) {
        fallar("El Id Proveedor no pertenece a un proveedor");
    }
    if ($precio !== "" && !es_decimal($precio)) {
        fallar("El precio tiene que ser un número");
    }
    if ($cantidad !== "" && !es_entero($cantidad)) {
        fallar("La cantidad tiene que ser un número entero");
    }
    $estado = (string)($p["estado"] ?? "");
    $ubicacion = (string)($p["ubicacion"] ?? "");
    return [
        "nombre" => $nombre,
        "tipo" => (string)($p["tipo"] ?? ""),
        "precio" => $precio !== "" ? a_decimal($precio) : null,
        "id_proveedor" => $id_prov !== "" ? (int)$id_prov : null,
        "cantidad" => $cantidad !== "" ? (int)$cantidad : null,
        "estado" => $estado !== "" ? $estado : "disponible",
        "ubicacion" => $ubicacion !== "" ? $ubicacion : "Depósito",
    ];
}
