BEGIN;

CREATE SCHEMA gestion_empresarial;
REVOKE ALL ON SCHEMA gestion_empresarial FROM PUBLIC, anon, authenticated, service_role;

CREATE TABLE gestion_empresarial.cargos (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT,
    activo BOOLEAN NOT NULL DEFAULT true,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE gestion_empresarial.cargos ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE gestion_empresarial.cargos FROM PUBLIC, anon, authenticated, service_role;
REVOKE ALL ON SEQUENCE gestion_empresarial.cargos_id_seq FROM PUBLIC, anon, authenticated, service_role;

INSERT INTO gestion_empresarial.cargos (nombre) VALUES
    ('Analista de Operaciones'),
    ('Coordinador de Proyectos'),
    ('Especialista de Soporte'),
    ('Auxiliar Administrativo'),
    ('Líder de Calidad');

COMMIT;
