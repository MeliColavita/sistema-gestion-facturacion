DROP DATABASE IF EXISTS clientes;
CREATE DATABASE clientes;
USE clientes;

-- ===== ROLES Y USUARIOS =====
-- Toda persona (admin, gerente, vendedor, cliente, proveedor) es una fila de "usuarios".
-- Su rol está en "usuxroles" y puede tener varios (ej: gerente y vendedor, o proveedor y cliente).
-- Baja lógica: habilitado = 0 en vez de borrar.
CREATE TABLE roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    rol VARCHAR(20),
    habilitado INT DEFAULT 1
);

CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(20) UNIQUE,  -- solo quien tiene acceso al sistema
    contrasena VARCHAR(20),
    nombre VARCHAR(30),
    apellido VARCHAR(30),
    dni VARCHAR(15),
    razon_social VARCHAR(50),    -- clientes y proveedores
    cuit VARCHAR(15),            -- proveedores
    pagina_web VARCHAR(50),      -- proveedores
    edad INT,                    -- empleados
    departamento VARCHAR(30),    -- empleados
    id_ubicacion INT,            -- FK -> usuarioxubicaciones.id (se agrega abajo)
    id_contacto INT,             -- FK -> usuarioxcontactos.id (se agrega abajo)
    habilitado INT DEFAULT 1
);

CREATE TABLE usuxroles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT,
    id_rol INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id),
    FOREIGN KEY (id_rol) REFERENCES roles(id)
);

-- ===== CATÁLOGOS (cada dato se guarda una sola vez) =====
CREATE TABLE paises         (id INT AUTO_INCREMENT PRIMARY KEY, pais VARCHAR(30),      habilitado INT DEFAULT 1);
CREATE TABLE provincias     (id INT AUTO_INCREMENT PRIMARY KEY, provincia VARCHAR(30), habilitado INT DEFAULT 1);
CREATE TABLE ciudades       (id INT AUTO_INCREMENT PRIMARY KEY, ciudad VARCHAR(30),    habilitado INT DEFAULT 1);
CREATE TABLE codigopostales (id INT AUTO_INCREMENT PRIMARY KEY, cp VARCHAR(10),        habilitado INT DEFAULT 1);
CREATE TABLE direcciones    (id INT AUTO_INCREMENT PRIMARY KEY, direccion VARCHAR(50), habilitado INT DEFAULT 1);
CREATE TABLE telefonos      (id INT AUTO_INCREMENT PRIMARY KEY, telefono VARCHAR(20),  habilitado INT DEFAULT 1);
CREATE TABLE mails          (id INT AUTO_INCREMENT PRIMARY KEY, mail VARCHAR(50),      habilitado INT DEFAULT 1);
CREATE TABLE redessociales  (id INT AUTO_INCREMENT PRIMARY KEY, redsocial VARCHAR(50), habilitado INT DEFAULT 1);

-- ===== UBICACIÓN DE LA PERSONA =====
-- usuarios.id_ubicacion -> usuarioxubicaciones -> localidad (país, provincia, ciudad) y dirección.
-- Hay referencias circulares: los FK "de vuelta" se agregan con ALTER TABLE.
CREATE TABLE usuarioxubicaciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT,
    id_localidad INT,
    id_direccion INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
);

CREATE TABLE ubicacionxlocalidades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_ubicacion INT,
    id_pais INT,
    id_provincia INT,
    id_localidades INT,  -- id de la ciudad
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_ubicacion) REFERENCES usuarioxubicaciones(id),
    FOREIGN KEY (id_pais) REFERENCES paises(id),
    FOREIGN KEY (id_provincia) REFERENCES provincias(id),
    FOREIGN KEY (id_localidades) REFERENCES ciudades(id)
);

CREATE TABLE ubicacionxdireccion (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_ubicacion INT,
    id_direccion INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_ubicacion) REFERENCES usuarioxubicaciones(id),
    FOREIGN KEY (id_direccion) REFERENCES direcciones(id)
);

ALTER TABLE usuarioxubicaciones
    ADD CONSTRAINT fk_ubic_localidad FOREIGN KEY (id_localidad) REFERENCES ubicacionxlocalidades(id);
ALTER TABLE usuarioxubicaciones
    ADD CONSTRAINT fk_ubic_direccion FOREIGN KEY (id_direccion) REFERENCES ubicacionxdireccion(id);

CREATE TABLE localidadxpaises (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_localidad INT,
    id_pais INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_localidad) REFERENCES ubicacionxlocalidades(id),
    FOREIGN KEY (id_pais) REFERENCES paises(id)
);

CREATE TABLE localidadxprovincias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_localidad INT,
    id_provincia INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_localidad) REFERENCES ubicacionxlocalidades(id),
    FOREIGN KEY (id_provincia) REFERENCES provincias(id)
);

-- el código postal va con la ciudad
CREATE TABLE localidadxciudades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_localidad INT,
    id_ciudad INT,
    id_cp INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_localidad) REFERENCES ubicacionxlocalidades(id),
    FOREIGN KEY (id_ciudad) REFERENCES ciudades(id),
    FOREIGN KEY (id_cp) REFERENCES codigopostales(id)
);

-- ===== CONTACTO DE LA PERSONA =====
-- usuarios.id_contacto -> usuarioxcontactos -> teléfono, mail y red social (una fila por cada uno).
CREATE TABLE usuarioxcontactos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT,
    id_telefono INT,
    id_mails INT,
    id_redes INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
);

CREATE TABLE contactoxtelefonos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_contacto INT,
    id_telefono INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_contacto) REFERENCES usuarioxcontactos(id),
    FOREIGN KEY (id_telefono) REFERENCES telefonos(id)
);

CREATE TABLE contactoxmails (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_contacto INT,
    id_mail INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_contacto) REFERENCES usuarioxcontactos(id),
    FOREIGN KEY (id_mail) REFERENCES mails(id)
);

CREATE TABLE contactoxredes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_contacto INT,
    id_redes INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_contacto) REFERENCES usuarioxcontactos(id),
    FOREIGN KEY (id_redes) REFERENCES redessociales(id)
);

ALTER TABLE usuarioxcontactos
    ADD CONSTRAINT fk_cont_telefono FOREIGN KEY (id_telefono) REFERENCES contactoxtelefonos(id);
ALTER TABLE usuarioxcontactos
    ADD CONSTRAINT fk_cont_mails FOREIGN KEY (id_mails) REFERENCES contactoxmails(id);
ALTER TABLE usuarioxcontactos
    ADD CONSTRAINT fk_cont_redes FOREIGN KEY (id_redes) REFERENCES contactoxredes(id);

ALTER TABLE usuarios
    ADD CONSTRAINT fk_usuarios_ubicacion FOREIGN KEY (id_ubicacion) REFERENCES usuarioxubicaciones(id);
ALTER TABLE usuarios
    ADD CONSTRAINT fk_usuarios_contacto FOREIGN KEY (id_contacto) REFERENCES usuarioxcontactos(id);

-- ===== PRODUCTOS =====
-- Estado y cantidad en productoxcantidad; ubicación física en productoxubicaciones.
-- id_proveedor es una persona con rol proveedor.
CREATE TABLE estados (
    id INT AUTO_INCREMENT PRIMARY KEY,
    estado VARCHAR(20),
    habilitado INT DEFAULT 1
);

CREATE TABLE ubicaciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ubicacion VARCHAR(30),
    habilitado INT DEFAULT 1
);

CREATE TABLE productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(30),
    tipo VARCHAR(20),
    precio FLOAT,
    id_cantidad INT,     -- FK -> productoxcantidad.id (se agrega abajo)
    id_ubicacion INT,    -- FK -> productoxubicaciones.id (se agrega abajo)
    id_proveedor INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_proveedor) REFERENCES usuarios(id)
);

CREATE TABLE productoxcantidad (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_producto INT,
    id_estado INT,
    cantidad INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_producto) REFERENCES productos(id),
    FOREIGN KEY (id_estado) REFERENCES estados(id)
);

CREATE TABLE productoxubicaciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_producto INT,
    id_ubicacion INT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_producto) REFERENCES productos(id),
    FOREIGN KEY (id_ubicacion) REFERENCES ubicaciones(id)
);

ALTER TABLE productos
    ADD CONSTRAINT fk_productos_idcantidad FOREIGN KEY (id_cantidad) REFERENCES productoxcantidad(id);
ALTER TABLE productos
    ADD CONSTRAINT fk_productos_idubicacion FOREIGN KEY (id_ubicacion) REFERENCES productoxubicaciones(id);

-- ===== FACTURACIÓN =====
-- id_empleado e id_cliente son personas (usuarios); la fecha se completa sola.
CREATE TABLE facturas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_empleado INT,
    id_cliente INT,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_final FLOAT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_empleado) REFERENCES usuarios(id),
    FOREIGN KEY (id_cliente) REFERENCES usuarios(id)
);

CREATE TABLE detalle_factura (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_factura INT,
    id_producto INT,
    cantidad INT,
    valor_unidad FLOAT,
    descuento FLOAT,
    total FLOAT,
    habilitado INT DEFAULT 1,
    FOREIGN KEY (id_factura) REFERENCES facturas(id),
    FOREIGN KEY (id_producto) REFERENCES productos(id)
);
