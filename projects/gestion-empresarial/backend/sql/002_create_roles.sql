BEGIN;

CREATE TABLE gestion_empresarial.roles (
    nombre VARCHAR(32) PRIMARY KEY
);

CREATE TABLE gestion_empresarial.usuario_roles (
    usuario_id UUID NOT NULL REFERENCES auth.users (id) ON DELETE CASCADE,
    rol_nombre VARCHAR(32) NOT NULL REFERENCES gestion_empresarial.roles (nombre) ON DELETE RESTRICT,
    PRIMARY KEY (usuario_id, rol_nombre)
);

ALTER TABLE gestion_empresarial.roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE gestion_empresarial.usuario_roles ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON TABLE gestion_empresarial.roles, gestion_empresarial.usuario_roles
    FROM PUBLIC, anon, authenticated, service_role;

INSERT INTO gestion_empresarial.roles (nombre) VALUES ('administrador'), ('consulta');

COMMIT;
