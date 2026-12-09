<?php
// Recibe {"id": 5, "datos": {...}, "roles_dar": [...], "roles_quitar": [...]}.
// Modifica los datos y ajusta los roles en una sola transacción.
require_once "config.php";
require_once "personas.php";
$id = (int)($entrada["id"] ?? 0);
$datos = $entrada["datos"] ?? [];
$dar = $entrada["roles_dar"] ?? [];
$quitar = $entrada["roles_quitar"] ?? [];
validar_roles($dar);
validar_roles($quitar);
if (!existe($com, $id)) {
    fallar("La persona no existe", 404);
}
validar_persona($com, $datos, $id);
$com->begin_transaction();
actualizar($com, $id, $datos);
foreach ($dar as $rol) {
    asignar_rol($com, $id, $rol);
}
foreach ($quitar as $rol) {
    quitar_rol($com, $id, $rol);
}
$com->commit();
responder(["ok" => true]);
