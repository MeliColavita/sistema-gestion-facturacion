<?php
// Crea la factura (la fecha la pone la base). El cliente debe tener rol cliente.
require_once "stock.php";
$empleado = trim((string)($entrada["empleado"] ?? ""));
$cliente = trim((string)($entrada["cliente"] ?? ""));
if (!es_entero($empleado) || !es_entero($cliente)) {
    fallar("Id Empleado e Id Cliente tienen que ser números");
}
if (!existe($com, (int)$empleado)) {
    fallar("El Id Empleado no existe");
}
if (!tiene_rol($com, (int)$cliente, "cliente")) {
    fallar("El Id Cliente no pertenece a un cliente");
}
$id = insertar($com, "INSERT INTO facturas(id_empleado, id_cliente) VALUES (?, ?)", [(int)$empleado, (int)$cliente]);
$fila = una_fila($com, "SELECT DATE_FORMAT(fecha, '%d/%m/%Y %H:%i') FROM facturas WHERE id = ?", [$id]);
responder(["id" => $id, "fecha" => $fila[0]]);
