<?php
// Valida usuario y contraseña. Devuelve una fila [id, usuario, rol] por cada rol habilitado del usuario.
require_once "config.php";
$usuario = (string)($entrada["usuario"] ?? "");
$contrasena = (string)($entrada["contrasena"] ?? "");
if ($usuario === "") {
    responder([]);
}
$sql = "SELECT u.id, u.usuario, r.rol
FROM usuarios u
JOIN usuxroles ur ON ur.id_usuario = u.id
JOIN roles r ON ur.id_rol = r.id
WHERE u.usuario = ? AND u.contrasena = ?
AND u.habilitado = 1 AND ur.habilitado = 1 AND r.habilitado = 1";
responder(filas($com, $sql, [$usuario, $contrasena]));
