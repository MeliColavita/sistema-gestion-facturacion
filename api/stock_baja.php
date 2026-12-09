<?php
// Baja lógica: el producto queda con habilitado = 0 (las facturas viejas lo siguen mostrando).
require_once "config.php";
$ids = $entrada["ids"] ?? [];
$com->begin_transaction();
foreach ($ids as $id) {
    ejecutar($com, "UPDATE productos SET habilitado = 0 WHERE id = ?", [(int)$id]);
}
$com->commit();
responder(["ok" => true]);
