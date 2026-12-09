<?php
// Herramienta para cargar facturas "históricas" de prueba: guarda cada factura con SU fecha y su detalle, SIN tocar el stock.
// La usa cargar_ventas_prueba.py. Las ventas reales se hacen con factura_crear.php y factura_detalle_insertar.php.
// Recibe {"facturas": [{"id_empleado": 1, "id_cliente": 7, "fecha": "2026-05-03 10:15:00",
//                       "detalles": [{"id_producto": 2, "cantidad": 3, "valor": "8500", "descuento": 5}]}]}
require_once "facturas.php";
$facturas = $entrada["facturas"] ?? [];
if (!is_array($facturas) || !$facturas) {
    fallar("No llegaron facturas para cargar");
}
$com->begin_transaction();
foreach ($facturas as $f) {
    $fecha = DateTime::createFromFormat("Y-m-d H:i:s", (string)($f["fecha"] ?? ""));
    if (!$fecha) {
        fallar("La fecha tiene que tener el formato AAAA-MM-DD HH:MM:SS");
    }
    $id_empleado = (int)($f["id_empleado"] ?? 0);
    $id_cliente = (int)($f["id_cliente"] ?? 0);
    if (!existe($com, $id_empleado)) {
        fallar("El empleado $id_empleado no existe");
    }
    if (!tiene_rol($com, $id_cliente, "cliente")) {
        fallar("El Id $id_cliente no pertenece a un cliente");
    }
    $id_factura = insertar($com, "INSERT INTO facturas(id_empleado, id_cliente, fecha) VALUES (?, ?, ?)",
        [$id_empleado, $id_cliente, $fecha->format("Y-m-d H:i:s")]);
    $suma = 0;
    foreach (($f["detalles"] ?? []) as $d) {
        [$id_prod, $cant, $valor, $descuento, $total] = leer_linea($d);   // mismas validaciones y mismo cálculo que una venta real
        insertar($com, "INSERT INTO detalle_factura(id_factura, id_producto, cantidad, valor_unidad, descuento, total) VALUES (?, ?, ?, ?, ?, ?)",
            [$id_factura, $id_prod, $cant, $valor, $descuento, $total]);
        $suma += $total;
    }
    ejecutar($com, "UPDATE facturas SET total_final = ? WHERE id = ?", [round($suma, 2), $id_factura]);
}
$com->commit();
responder(["cargadas" => count($facturas)]);
