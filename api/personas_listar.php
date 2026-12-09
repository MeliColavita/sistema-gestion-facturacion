<?php
// Recibe {"roles": ["cliente"]} y devuelve las personas habilitadas con alguno de esos roles.
require_once "config.php";
require_once "personas.php";
$roles = $entrada["roles"] ?? [];
validar_roles($roles);
if (!$roles) {
    responder([]);
}
responder(listar($com, $roles));
