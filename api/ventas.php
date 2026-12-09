<?php
// Una fila por producto facturado, para la ventana de análisis (pandas arma el DataFrame con esto).
// query() y no consulta preparada: así los FLOAT llegan como texto limpio ("12.5").
// El total de cada línea ya trae el descuento general de la factura: se reparte en proporción al subtotal (total_final / subtotal).
// Si la factura no tiene total_final guardado, el factor es 1 y el total queda igual.
require_once "config.php";
$resultado = $com->query("SELECT f.id, p.nombre, p.tipo, dv.valor_unidad, dv.cantidad, f.fecha,
ROUND(dv.total * COALESCE(f.total_final / NULLIF(s.subtotal, 0), 1), 2)
FROM detalle_factura dv
JOIN facturas f ON dv.id_factura = f.id
JOIN productos p ON dv.id_producto = p.id
JOIN (SELECT id_factura, SUM(total) AS subtotal FROM detalle_factura WHERE habilitado = 1 GROUP BY id_factura) s ON s.id_factura = f.id
WHERE dv.habilitado = 1 AND f.habilitado = 1
ORDER BY f.fecha");
responder($resultado->fetch_all(MYSQLI_NUM));
