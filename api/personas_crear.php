<?php
// Recibe {"datos": {...}, "roles": [...]} y da de alta a la persona con sus roles.
require_once "config.php";
require_once "personas.php";
$datos = $entrada["datos"] ?? [];
$roles = $entrada["roles"] ?? [];
validar_roles($roles);
validar_persona($com, $datos, 0);
$com->begin_transaction();
$id = crear($com, $datos, $roles);
$com->commit();
responder(["id" => $id]);
