-- Esquema y datos de prueba para la app vulnerable (solo staging).
DROP TABLE IF EXISTS usuarios;
DROP TABLE IF EXISTS productos;

CREATE TABLE usuarios (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT NOT NULL,
    clave   TEXT NOT NULL,
    rol     TEXT NOT NULL DEFAULT 'usuario'
);

CREATE TABLE productos (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    precio REAL NOT NULL
);

-- Usuarios de prueba (claves ficticias, solo para la demostración)
INSERT INTO usuarios (usuario, clave, rol) VALUES
    ('admin', 'S3gur0_Admin!', 'admin'),
    ('ana',   'ana123',        'usuario'),
    ('luis',  'luis123',       'usuario');

-- Catálogo de productos de prueba
INSERT INTO productos (nombre, precio) VALUES
    ('Teclado mecánico', 45.00),
    ('Mouse inalámbrico', 25.50),
    ('Monitor 24"', 150.00),
    ('Audífonos', 60.00),
    ('Webcam HD', 40.00);
