-- Ejecutar en la base de gestión ANTES de desplegar. Solo agrega; se puede correr más de una vez.
CREATE TABLE IF NOT EXISTS clientes (
    id SERIAL PRIMARY KEY,
    razon_social VARCHAR(150) NOT NULL,
    nombre_comercial VARCHAR(150),
    cuit VARCHAR(11) NOT NULL UNIQUE,
    condicion_iva INTEGER NOT NULL DEFAULT 1,
    domicilio VARCHAR(200) NOT NULL,
    telefono VARCHAR(50),
    email VARCHAR(100),
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMP DEFAULT now(),
    actualizado_en TIMESTAMP DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_clientes_id ON clientes (id);
ALTER TABLE viajes ADD COLUMN IF NOT EXISTS cliente_id INTEGER REFERENCES clientes (id);
CREATE INDEX IF NOT EXISTS ix_viajes_cliente_id ON viajes (cliente_id);
ALTER TABLE ingresos ADD COLUMN IF NOT EXISTS factura_id INTEGER;
CREATE UNIQUE INDEX IF NOT EXISTS ux_ingresos_factura_id ON ingresos (factura_id);
