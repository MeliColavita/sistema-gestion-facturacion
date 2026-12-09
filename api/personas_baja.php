<?php
// Recibe {"ids": [1, 2], "roles": ["cliente"]}: baja lógica de esos roles para cada persona.
require_once "config.php";
require_once "personas.php";
$ids = $entrada["ids"] ?? [];
$roles = $entrada["roles"] ?? [];
validar_roles($roles);
$com->begin_transaction();
foreach ($ids as $id) {
    foreach ($roles as $rol) {
        quitar_rol($com, (int)$id, $rol);
    }
}
$com->commit();
responder(["ok" => true]);
