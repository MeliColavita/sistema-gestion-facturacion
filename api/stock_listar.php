<?php
// Devuelve los productos habilitados (LEFT JOIN en ubicación para que aparezcan aunque no tengan).
// Se usa query() y no una consulta preparada para que los FLOAT (precio) lleguen como texto "12.5"
// y no como 12.500000190734863.
require_once "config.php";
$resultado = $com->query("SELECT p.id, p.nombre, p.id_proveedor, p.tipo, p.precio, pxc.cantidad, e.estado, u.ubicacion
FROM productos p
JOIN productoxcantidad pxc ON p.id_cantidad = pxc.id
JOIN estados e ON pxc.id_estado = e.id
LEFT JOIN productoxubicaciones pxu ON p.id_ubicacion = pxu.id
LEFT JOIN ubicaciones u ON pxu.id_ubicacion = u.id
WHERE p.habilitado = 1");
responder($resultado->fetch_all(MYSQLI_NUM));
