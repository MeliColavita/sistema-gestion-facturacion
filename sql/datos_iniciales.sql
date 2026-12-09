USE clientes;

-- Roles
INSERT INTO roles(rol) VALUES ('admin'), ('gerente'), ('vendedor'), ('cliente'), ('proveedor');

-- Personas con acceso al sistema (contraseña 1234). gerven1 tiene dos roles.
INSERT INTO usuarios(usuario, contrasena, nombre, apellido, dni) VALUES
('admin1', '1234', 'Admin', 'Uno', '30111222'),
('gerente1', '1234', 'Gerente', 'Uno', '30222333'),
('vendedor1', '1234', 'Vendedor', 'Uno', '30333444'),
('gerven1', '1234', 'Gerente', 'Vendedor', '30444555');

INSERT INTO usuxroles(id_usuario, id_rol)
SELECT u.id, r.id FROM usuarios u, roles r
WHERE (u.usuario = 'admin1' AND r.rol = 'admin')
   OR (u.usuario = 'gerente1' AND r.rol = 'gerente')
   OR (u.usuario = 'vendedor1' AND r.rol = 'vendedor')
   OR (u.usuario = 'gerven1' AND r.rol IN ('gerente', 'vendedor'));

-- Un cliente y un proveedor que también compra (no tienen acceso al sistema)
INSERT INTO usuarios(nombre, apellido, dni) VALUES ('Juan', 'Pérez', '28999888');
INSERT INTO usuarios(nombre, razon_social, cuit) VALUES ('Distribuidora Sur', 'Distribuidora Sur SA', '30-12345678-9');

INSERT INTO usuxroles(id_usuario, id_rol)
SELECT u.id, r.id FROM usuarios u, roles r
WHERE (u.dni = '28999888' AND r.rol = 'cliente')
   OR (u.cuit = '30-12345678-9' AND r.rol IN ('proveedor', 'cliente'));

-- Catálogos de productos
INSERT INTO estados(estado) VALUES ('disponible'), ('agotado');
INSERT INTO ubicaciones(ubicacion) VALUES ('Depósito'), ('Salón de ventas');
