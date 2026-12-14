/* =====================================================================
   SCRIPT PARA SUPABASE (PostgreSQL 15+)
   ---------------------------------------------------------------------
   CÓMO USARLO
   1. Supabase → SQL Editor → New query → pegue TODO este archivo → Run.
      (Supabase avisa que el script es destructivo por el DROP SCHEMA: confirme.
       ¡Ojo! Volver a ejecutarlo BORRA el esquema turismo y sus datos.)
   2. Para usar las tablas desde la API de Supabase (supabase-js / REST):
      Project Settings → Data API → Exposed schemas → agregue "turismo" → Save.
   3. La sección 13 (datos de prueba) es opcional: bórrela si no la quiere.
   4. Al final se muestra un resumen: 58 tablas, 2 vistas, triggers y políticas.

   QUÉ SE AGREGÓ AL MODELO ORIGINAL v2 (todo lo demás está igual)
   - Funciones con search_path fijo (recomendación de seguridad de Supabase y
     necesario para que los triggers funcionen cuando se usa la API).
   - Vistas con security_invoker = true (respetan la seguridad por filas).
   - 7b. Validación de coherencia territorial (corregimiento y vereda del municipio).
   - 9b. Datos territoriales base: Valle del Cauca y Guacarí (DANE).
   - 12. Seguridad de Supabase: permisos por rol y RLS en las 58 tablas.
         · anon (visitante sin sesión): solo lectura de catálogos, territorio,
           entidades de emergencia, prestadores activos y recorridos PUBLICADOS.
         · authenticated (usuario con sesión): lectura y escritura completas.
         · service_role / backend: acceso total (Supabase omite RLS para este rol).
   - 13. Datos de prueba que llenan TODAS las tablas con un recorrido completo.
   - 14. Resumen de verificación.
   ===================================================================== */

/* =====================================================================
   BASE DE DATOS : TURISMO DE NATURALEZA Y NEGOCIOS VERDES - MADREVIEJA VIDELES
   Versión       : 2.0   |   Motor: PostgreSQL 13+
   Fuentes       : FRM-POR-MV-02 (Formulario Portafolio de Servicios PST)
                   FT-TN-MV-01  (Ficha Técnica de Recorrido)

   ESTÁNDAR DE NOMENCLATURA
   ---------------------------------------------------------------------
   Tablas        : snake_case, español, SINGULAR, sin abreviaturas.
                   Catálogos: prefijo cat_.  Vistas: prefijo vw_.
                   Tabla puente N:M: <entidad_a>_<entidad_b>.
   Claves        : PK  = id_<tabla>  (catálogos: id_<nombre sin cat_>)
                   FK  = mismo nombre de la PK que referencia
                         (rol distinto => id_<rol>, p. ej. id_prestador_lider).
   Catálogos     : codigo (único, MAYÚSCULAS), nombre, descripcion, esta_activo.
   Booleanos     : esta_*, es_*, tiene_*, acepta_*, autoriza_*.
   Fechas        : fecha_*  (date) ; auditoría: creado_en / actualizado_en (timestamptz).
   Unidades      : sufijo explícito (_km, _m, _msnm, _minutos, _anios, _cop, _porcentaje).
   Restricciones : pk_<tabla> | fk_<tabla>_<tabla_referenciada> |
                   uq_<tabla>_<campos> | ck_<tabla>_<regla> | ix_<tabla>_<campos>
   Triggers      : trg_<tabla>_<accion>
   ===================================================================== */

DROP SCHEMA IF EXISTS turismo CASCADE;
CREATE SCHEMA turismo;
SET search_path TO turismo;

/* =====================================================================
   0. FUNCIONES DE SOPORTE
   ===================================================================== */
CREATE OR REPLACE FUNCTION fn_actualizar_fecha_modificacion() RETURNS trigger AS $$
BEGIN
    NEW.actualizado_en := now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SET search_path = turismo;

/* =====================================================================
   1. CATÁLOGOS (reemplazan las casillas [ ] y listas cerradas de los formularios)
   ===================================================================== */
CREATE TABLE cat_tipo_canal_contacto (
    id_tipo_canal_contacto smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_tipo_canal_contacto PRIMARY KEY (id_tipo_canal_contacto),
    CONSTRAINT uq_cat_tipo_canal_contacto_codigo UNIQUE (codigo)
);

CREATE TABLE cat_tipo_respaldo (
    id_tipo_respaldo smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_tipo_respaldo PRIMARY KEY (id_tipo_respaldo),
    CONSTRAINT uq_cat_tipo_respaldo_codigo UNIQUE (codigo)
);

CREATE TABLE cat_servicio_complementario (
    id_servicio_complementario smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_servicio_complementario PRIMARY KEY (id_servicio_complementario),
    CONSTRAINT uq_cat_servicio_complementario_codigo UNIQUE (codigo)
);

CREATE TABLE cat_tipo_foto (
    id_tipo_foto  smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_tipo_foto PRIMARY KEY (id_tipo_foto),
    CONSTRAINT uq_cat_tipo_foto_codigo UNIQUE (codigo)
);

CREATE TABLE cat_estado_diligenciamiento (
    id_estado_diligenciamiento smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_estado_diligenciamiento PRIMARY KEY (id_estado_diligenciamiento),
    CONSTRAINT uq_cat_estado_diligenciamiento_codigo UNIQUE (codigo)
);

CREATE TABLE cat_modalidad_recorrido (
    id_modalidad_recorrido smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_modalidad_recorrido PRIMARY KEY (id_modalidad_recorrido),
    CONSTRAINT uq_cat_modalidad_recorrido_codigo UNIQUE (codigo)
);

CREATE TABLE cat_estado_recorrido (
    id_estado_recorrido smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_estado_recorrido PRIMARY KEY (id_estado_recorrido),
    CONSTRAINT uq_cat_estado_recorrido_codigo UNIQUE (codigo)
);

CREATE TABLE cat_eje_tematico (
    id_eje_tematico smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_eje_tematico PRIMARY KEY (id_eje_tematico),
    CONSTRAINT uq_cat_eje_tematico_codigo UNIQUE (codigo)
);

CREATE TABLE cat_tipo_acceso_vial (
    id_tipo_acceso_vial smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_tipo_acceso_vial PRIMARY KEY (id_tipo_acceso_vial),
    CONSTRAINT uq_cat_tipo_acceso_vial_codigo UNIQUE (codigo)
);

CREATE TABLE cat_nivel_dificultad (
    id_nivel_dificultad smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_nivel_dificultad PRIMARY KEY (id_nivel_dificultad),
    CONSTRAINT uq_cat_nivel_dificultad_codigo UNIQUE (codigo)
);

CREATE TABLE cat_temporada (
    id_temporada  smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_temporada PRIMARY KEY (id_temporada),
    CONSTRAINT uq_cat_temporada_codigo UNIQUE (codigo)
);

CREATE TABLE cat_publico_objetivo (
    id_publico_objetivo smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_publico_objetivo PRIMARY KEY (id_publico_objetivo),
    CONSTRAINT uq_cat_publico_objetivo_codigo UNIQUE (codigo)
);

CREATE TABLE cat_servicio_incluido (
    id_servicio_incluido smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_servicio_incluido PRIMARY KEY (id_servicio_incluido),
    CONSTRAINT uq_cat_servicio_incluido_codigo UNIQUE (codigo)
);

CREATE TABLE cat_perfil_talento_humano (
    id_perfil_talento_humano smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_perfil_talento_humano PRIMARY KEY (id_perfil_talento_humano),
    CONSTRAINT uq_cat_perfil_talento_humano_codigo UNIQUE (codigo)
);

CREATE TABLE cat_equipamiento (
    id_equipamiento smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_equipamiento PRIMARY KEY (id_equipamiento),
    CONSTRAINT uq_cat_equipamiento_codigo UNIQUE (codigo)
);

CREATE TABLE cat_tipo_estacion (
    id_tipo_estacion smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_tipo_estacion PRIMARY KEY (id_tipo_estacion),
    CONSTRAINT uq_cat_tipo_estacion_codigo UNIQUE (codigo)
);

CREATE TABLE cat_categoria_riesgo (
    id_categoria_riesgo smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_categoria_riesgo PRIMARY KEY (id_categoria_riesgo),
    CONSTRAINT uq_cat_categoria_riesgo_codigo UNIQUE (codigo)
);

CREATE TABLE cat_nivel_riesgo (
    id_nivel_riesgo smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_nivel_riesgo PRIMARY KEY (id_nivel_riesgo),
    CONSTRAINT uq_cat_nivel_riesgo_codigo UNIQUE (codigo)
);

CREATE TABLE cat_riesgo (
    id_riesgo     smallint GENERATED ALWAYS AS IDENTITY,
    id_categoria_riesgo smallint NOT NULL,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    medida_preventiva_sugerida text,
    protocolo_reaccion_sugerido text,
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_riesgo PRIMARY KEY (id_riesgo),
    CONSTRAINT uq_cat_riesgo_codigo UNIQUE (codigo),
    CONSTRAINT fk_cat_riesgo_cat_categoria_riesgo FOREIGN KEY (id_categoria_riesgo)
        REFERENCES cat_categoria_riesgo (id_categoria_riesgo)
);
CREATE INDEX ix_cat_riesgo_id_categoria_riesgo ON cat_riesgo (id_categoria_riesgo);

CREATE TABLE cat_requisito_legal (
    id_requisito_legal smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_requisito_legal PRIMARY KEY (id_requisito_legal),
    CONSTRAINT uq_cat_requisito_legal_codigo UNIQUE (codigo)
);

CREATE TABLE cat_criterio_sostenibilidad (
    id_criterio_sostenibilidad smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_criterio_sostenibilidad PRIMARY KEY (id_criterio_sostenibilidad),
    CONSTRAINT uq_cat_criterio_sostenibilidad_codigo UNIQUE (codigo)
);

CREATE TABLE cat_item_alistamiento (
    id_item_alistamiento smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_item_alistamiento PRIMARY KEY (id_item_alistamiento),
    CONSTRAINT uq_cat_item_alistamiento_codigo UNIQUE (codigo)
);

CREATE TABLE cat_tipo_tarifa (
    id_tipo_tarifa smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_tipo_tarifa PRIMARY KEY (id_tipo_tarifa),
    CONSTRAINT uq_cat_tipo_tarifa_codigo UNIQUE (codigo)
);

CREATE TABLE cat_tipo_entidad_emergencia (
    id_tipo_entidad_emergencia smallint GENERATED ALWAYS AS IDENTITY,
    codigo        varchar(40)  NOT NULL,
    nombre        varchar(150) NOT NULL,
    descripcion   varchar(300),
    esta_activo   boolean      NOT NULL DEFAULT true,
    CONSTRAINT pk_cat_tipo_entidad_emergencia PRIMARY KEY (id_tipo_entidad_emergencia),
    CONSTRAINT uq_cat_tipo_entidad_emergencia_codigo UNIQUE (codigo)
);

/* =====================================================================
   2. DIVISIÓN POLÍTICO-ADMINISTRATIVA
   ===================================================================== */
CREATE TABLE departamento (
    id_departamento smallint GENERATED ALWAYS AS IDENTITY,
    codigo_dane   varchar(2)   NOT NULL,
    nombre        varchar(80)  NOT NULL,
    CONSTRAINT pk_departamento PRIMARY KEY (id_departamento),
    CONSTRAINT uq_departamento_codigo_dane UNIQUE (codigo_dane),
    CONSTRAINT uq_departamento_nombre UNIQUE (nombre)
);

CREATE TABLE municipio (
    id_municipio  integer GENERATED ALWAYS AS IDENTITY,
    id_departamento smallint NOT NULL,
    codigo_dane   varchar(5)   NOT NULL,
    nombre        varchar(80)  NOT NULL,
    CONSTRAINT pk_municipio PRIMARY KEY (id_municipio),
    CONSTRAINT uq_municipio_codigo_dane UNIQUE (codigo_dane),
    CONSTRAINT uq_municipio_departamento_nombre UNIQUE (id_departamento, nombre),
    CONSTRAINT fk_municipio_departamento FOREIGN KEY (id_departamento)
        REFERENCES departamento (id_departamento)
);

CREATE TABLE corregimiento (
    id_corregimiento integer GENERATED ALWAYS AS IDENTITY,
    id_municipio  integer      NOT NULL,
    nombre        varchar(80)  NOT NULL,
    CONSTRAINT pk_corregimiento PRIMARY KEY (id_corregimiento),
    CONSTRAINT uq_corregimiento_municipio_nombre UNIQUE (id_municipio, nombre),
    CONSTRAINT fk_corregimiento_municipio FOREIGN KEY (id_municipio)
        REFERENCES municipio (id_municipio)
);

CREATE TABLE vereda (
    id_vereda     integer GENERATED ALWAYS AS IDENTITY,
    id_municipio  integer      NOT NULL,
    id_corregimiento integer,
    nombre        varchar(80)  NOT NULL,
    CONSTRAINT pk_vereda PRIMARY KEY (id_vereda),
    CONSTRAINT uq_vereda_municipio_nombre UNIQUE (id_municipio, nombre),
    CONSTRAINT fk_vereda_municipio FOREIGN KEY (id_municipio)
        REFERENCES municipio (id_municipio),
    CONSTRAINT fk_vereda_corregimiento FOREIGN KEY (id_corregimiento)
        REFERENCES corregimiento (id_corregimiento)
);
CREATE INDEX ix_vereda_id_corregimiento ON vereda (id_corregimiento);

/* =====================================================================
   3. PERSONAS Y PRESTADORES DE SERVICIOS TURÍSTICOS (PST)
   Origen: Formulario Portafolio, Bloques A, C y D
   ===================================================================== */
CREATE TABLE persona (
    id_persona    integer GENERATED ALWAYS AS IDENTITY,
    nombre_completo  varchar(150) NOT NULL,
    numero_documento varchar(20),
    creado_en     timestamptz  NOT NULL DEFAULT now(),
    actualizado_en timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_persona PRIMARY KEY (id_persona),
    CONSTRAINT uq_persona_numero_documento UNIQUE (numero_documento)
);

CREATE TABLE prestador_turistico (
    id_prestador_turistico integer GENERATED ALWAYS AS IDENTITY,
    numero_registro        varchar(30),                -- N.° de Registro PST (encabezado)
    nombre_comercial       varchar(150) NOT NULL,      -- 1
    id_persona_representante integer    NOT NULL,      -- 2
    cargo_representante    varchar(100),               -- 2
    id_municipio           integer      NOT NULL,      -- 4 ubicación
    id_corregimiento       integer,
    id_vereda              integer,
    historia_emprendimiento varchar(600),              -- 5 storytelling (máx. 4 líneas)
    propuesta_valor        text,                       -- 6 sello diferencial
    tiene_logo_alta_resolucion boolean NOT NULL DEFAULT false,  -- 18
    colores_marca          varchar(200),               -- 18
    autoriza_uso_imagen    boolean      NOT NULL DEFAULT false, -- 19
    esta_activo            boolean      NOT NULL DEFAULT true,
    creado_en              timestamptz  NOT NULL DEFAULT now(),
    actualizado_en         timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT pk_prestador_turistico PRIMARY KEY (id_prestador_turistico),
    CONSTRAINT uq_prestador_turistico_numero_registro UNIQUE (numero_registro),
    CONSTRAINT fk_prestador_turistico_persona FOREIGN KEY (id_persona_representante)
        REFERENCES persona (id_persona),
    CONSTRAINT fk_prestador_turistico_municipio FOREIGN KEY (id_municipio)
        REFERENCES municipio (id_municipio),
    CONSTRAINT fk_prestador_turistico_corregimiento FOREIGN KEY (id_corregimiento)
        REFERENCES corregimiento (id_corregimiento),
    CONSTRAINT fk_prestador_turistico_vereda FOREIGN KEY (id_vereda)
        REFERENCES vereda (id_vereda)
);
CREATE INDEX ix_prestador_turistico_id_persona_representante ON prestador_turistico (id_persona_representante);
CREATE INDEX ix_prestador_turistico_id_municipio ON prestador_turistico (id_municipio);
CREATE INDEX ix_prestador_turistico_nombre_comercial ON prestador_turistico (nombre_comercial);

-- 4. Canales de contacto y reservas (WhatsApp, teléfono, correo, redes, web)
CREATE TABLE canal_contacto (
    id_canal_contacto      integer GENERATED ALWAYS AS IDENTITY,
    id_prestador_turistico integer      NOT NULL,
    id_tipo_canal_contacto smallint     NOT NULL,
    valor                  varchar(200) NOT NULL,
    es_principal           boolean      NOT NULL DEFAULT false,
    CONSTRAINT pk_canal_contacto PRIMARY KEY (id_canal_contacto),
    CONSTRAINT uq_canal_contacto_prestador_tipo_valor
        UNIQUE (id_prestador_turistico, id_tipo_canal_contacto, valor),
    CONSTRAINT fk_canal_contacto_prestador_turistico FOREIGN KEY (id_prestador_turistico)
        REFERENCES prestador_turistico (id_prestador_turistico) ON DELETE CASCADE,
    CONSTRAINT fk_canal_contacto_cat_tipo_canal_contacto FOREIGN KEY (id_tipo_canal_contacto)
        REFERENCES cat_tipo_canal_contacto (id_tipo_canal_contacto)
);
CREATE UNIQUE INDEX uq_canal_contacto_principal
    ON canal_contacto (id_prestador_turistico, id_tipo_canal_contacto) WHERE es_principal;

-- 3. Formalización y respaldos (RNT, Cámara de Comercio, Aval Negocio Verde, Tarjeta Guía, Asociación)
CREATE TABLE prestador_respaldo (
    id_prestador_turistico integer  NOT NULL,
    id_tipo_respaldo       smallint NOT NULL,
    identificador          varchar(150) NOT NULL,      -- N.° RNT, matrícula, aval, tarjeta o nombre de la asociación
    entidad_emisora        varchar(150),
    fecha_vencimiento      date,
    CONSTRAINT pk_prestador_respaldo PRIMARY KEY (id_prestador_turistico, id_tipo_respaldo),
    CONSTRAINT fk_prestador_respaldo_prestador_turistico FOREIGN KEY (id_prestador_turistico)
        REFERENCES prestador_turistico (id_prestador_turistico) ON DELETE CASCADE,
    CONSTRAINT fk_prestador_respaldo_cat_tipo_respaldo FOREIGN KEY (id_tipo_respaldo)
        REFERENCES cat_tipo_respaldo (id_tipo_respaldo)
);

-- 16. Servicios complementarios que el PST puede empaquetar
CREATE TABLE oferta_complementaria (
    id_prestador_turistico     integer  NOT NULL,
    id_servicio_complementario smallint NOT NULL,
    detalle                    varchar(250),
    CONSTRAINT pk_oferta_complementaria PRIMARY KEY (id_prestador_turistico, id_servicio_complementario),
    CONSTRAINT fk_oferta_complementaria_prestador_turistico FOREIGN KEY (id_prestador_turistico)
        REFERENCES prestador_turistico (id_prestador_turistico) ON DELETE CASCADE,
    CONSTRAINT fk_oferta_complementaria_cat_servicio_complementario FOREIGN KEY (id_servicio_complementario)
        REFERENCES cat_servicio_complementario (id_servicio_complementario)
);

-- 19. Banco fotográfico entregado
CREATE TABLE banco_fotografico (
    id_prestador_turistico integer  NOT NULL,
    id_tipo_foto           smallint NOT NULL,
    cantidad_fotos         smallint NOT NULL,
    CONSTRAINT pk_banco_fotografico PRIMARY KEY (id_prestador_turistico, id_tipo_foto),
    CONSTRAINT ck_banco_fotografico_cantidad CHECK (cantidad_fotos >= 0),
    CONSTRAINT fk_banco_fotografico_prestador_turistico FOREIGN KEY (id_prestador_turistico)
        REFERENCES prestador_turistico (id_prestador_turistico) ON DELETE CASCADE,
    CONSTRAINT fk_banco_fotografico_cat_tipo_foto FOREIGN KEY (id_tipo_foto)
        REFERENCES cat_tipo_foto (id_tipo_foto)
);

/* =====================================================================
   4. RECORRIDO (Portafolio Bloque B + Ficha Técnica secciones 1 a 6)
   ===================================================================== */
CREATE TABLE recorrido (
    id_recorrido           integer GENERATED ALWAYS AS IDENTITY,
    nombre_comercial       varchar(150) NOT NULL,       -- 7  / FT 1
    eslogan                varchar(250),                -- 8
    id_modalidad_recorrido smallint     NOT NULL,       -- 9  / FT 1 (individual | articulado)
    id_estado_recorrido    smallint     NOT NULL,
    id_prestador_lider     integer      NOT NULL,       -- FT 1 PST líder / ancla
    descripcion_experiencia text,                       -- 10
    relato_central         text,                        -- FT 3 tesis interpretativa
    creado_en              timestamptz  NOT NULL DEFAULT now(),
    actualizado_en         timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT pk_recorrido PRIMARY KEY (id_recorrido),
    CONSTRAINT uq_recorrido_lider_nombre UNIQUE (id_prestador_lider, nombre_comercial),
    CONSTRAINT fk_recorrido_cat_modalidad_recorrido FOREIGN KEY (id_modalidad_recorrido)
        REFERENCES cat_modalidad_recorrido (id_modalidad_recorrido),
    CONSTRAINT fk_recorrido_cat_estado_recorrido FOREIGN KEY (id_estado_recorrido)
        REFERENCES cat_estado_recorrido (id_estado_recorrido),
    CONSTRAINT fk_recorrido_prestador_turistico FOREIGN KEY (id_prestador_lider)
        REFERENCES prestador_turistico (id_prestador_turistico)
);
CREATE INDEX ix_recorrido_id_modalidad_recorrido ON recorrido (id_modalidad_recorrido);
CREATE INDEX ix_recorrido_id_estado_recorrido ON recorrido (id_estado_recorrido);

-- 1:1 Ubicación y puntos de encuentro (FT 1; Portafolio 12)
CREATE TABLE recorrido_ubicacion (
    id_recorrido       integer      NOT NULL,
    ecosistema_sector  varchar(100) NOT NULL DEFAULT 'Madrevieja Videles',
    punto_encuentro    varchar(250),
    punto_inicio       varchar(200),
    punto_finalizacion varchar(200),
    latitud_inicio     numeric(9,6),
    longitud_inicio    numeric(9,6),
    CONSTRAINT pk_recorrido_ubicacion PRIMARY KEY (id_recorrido),
    CONSTRAINT ck_recorrido_ubicacion_latitud  CHECK (latitud_inicio  BETWEEN -90  AND 90),
    CONSTRAINT ck_recorrido_ubicacion_longitud CHECK (longitud_inicio BETWEEN -180 AND 180),
    CONSTRAINT fk_recorrido_ubicacion_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE
);

-- 1:1 Caracterización técnica, física y de capacidad de carga (FT 2; Portafolio 12)
CREATE TABLE recorrido_caracterizacion (
    id_recorrido           integer  NOT NULL,
    duracion_minutos       integer,
    distancia_km           numeric(6,2),
    altitud_minima_msnm    integer,
    altitud_maxima_msnm    integer,
    desnivel_m             integer,
    id_nivel_dificultad    smallint,
    cantidad_minima_visitantes smallint,
    cantidad_maxima_visitantes smallint,
    visitantes_por_guia    smallint,
    hora_inicio_recomendada time,
    hora_fin_recomendada   time,
    edad_minima_anios      smallint,
    restricciones_medicas  text,
    accesibilidad_universal text,
    indumentaria_obligatoria text,                     -- FT 4
    CONSTRAINT pk_recorrido_caracterizacion PRIMARY KEY (id_recorrido),
    CONSTRAINT ck_recorrido_caracterizacion_duracion CHECK (duracion_minutos > 0),
    CONSTRAINT ck_recorrido_caracterizacion_distancia CHECK (distancia_km >= 0),
    CONSTRAINT ck_recorrido_caracterizacion_desnivel CHECK (desnivel_m >= 0),
    CONSTRAINT ck_recorrido_caracterizacion_altitud CHECK (altitud_maxima_msnm >= altitud_minima_msnm),
    CONSTRAINT ck_recorrido_caracterizacion_grupo CHECK (
        cantidad_minima_visitantes > 0 AND cantidad_maxima_visitantes >= cantidad_minima_visitantes),
    CONSTRAINT ck_recorrido_caracterizacion_guia CHECK (visitantes_por_guia > 0),
    CONSTRAINT ck_recorrido_caracterizacion_franja CHECK (hora_fin_recomendada > hora_inicio_recomendada),
    CONSTRAINT ck_recorrido_caracterizacion_edad CHECK (edad_minima_anios >= 0),
    CONSTRAINT fk_recorrido_caracterizacion_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_caracterizacion_cat_nivel_dificultad FOREIGN KEY (id_nivel_dificultad)
        REFERENCES cat_nivel_dificultad (id_nivel_dificultad)
);
CREATE INDEX ix_recorrido_caracterizacion_id_nivel_dificultad
    ON recorrido_caracterizacion (id_nivel_dificultad);

-- 1:1 Condiciones comerciales (Portafolio 14-15; FT 4 y 6)
CREATE TABLE recorrido_condicion_comercial (
    id_recorrido                integer NOT NULL,
    servicios_no_incluidos      text,                  -- 14 "No incluye"
    recomendaciones_visitante   text,                  -- 14
    porcentaje_anticipo         numeric(5,2),          -- 15 / FT 6
    dias_anticipacion_reserva   smallint,
    permite_reprogramacion_clima boolean NOT NULL DEFAULT false,
    porcentaje_comision_aliados numeric(5,2),
    politica_reserva_cancelacion text,
    CONSTRAINT pk_recorrido_condicion_comercial PRIMARY KEY (id_recorrido),
    CONSTRAINT ck_recorrido_condicion_comercial_anticipo CHECK (porcentaje_anticipo BETWEEN 0 AND 100),
    CONSTRAINT ck_recorrido_condicion_comercial_comision CHECK (porcentaje_comision_aliados BETWEEN 0 AND 100),
    CONSTRAINT ck_recorrido_condicion_comercial_dias CHECK (dias_anticipacion_reserva >= 0),
    CONSTRAINT fk_recorrido_condicion_comercial_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE
);

-- Prestadores aliados del recorrido articulado (FT 1; Portafolio 9)
CREATE TABLE recorrido_prestador_aliado (
    id_recorrido           integer NOT NULL,
    id_prestador_turistico integer NOT NULL,
    rol_servicio           varchar(200),
    CONSTRAINT pk_recorrido_prestador_aliado PRIMARY KEY (id_recorrido, id_prestador_turistico),
    CONSTRAINT fk_recorrido_prestador_aliado_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_prestador_aliado_prestador_turistico FOREIGN KEY (id_prestador_turistico)
        REFERENCES prestador_turistico (id_prestador_turistico)
);
CREATE INDEX ix_recorrido_prestador_aliado_id_prestador_turistico
    ON recorrido_prestador_aliado (id_prestador_turistico);

CREATE OR REPLACE FUNCTION fn_validar_aliado_distinto_lider() RETURNS trigger AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM recorrido r
                WHERE r.id_recorrido = NEW.id_recorrido
                  AND r.id_prestador_lider = NEW.id_prestador_turistico) THEN
        RAISE EXCEPTION 'El prestador % ya es el líder del recorrido %',
            NEW.id_prestador_turistico, NEW.id_recorrido;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SET search_path = turismo;

CREATE TRIGGER trg_recorrido_prestador_aliado_validar
    BEFORE INSERT OR UPDATE ON recorrido_prestador_aliado
    FOR EACH ROW EXECUTE FUNCTION fn_validar_aliado_distinto_lider();

-- 17. Articulación potencial con otros prestadores / servicios del territorio
CREATE TABLE articulacion_potencial (
    id_articulacion_potencial integer GENERATED ALWAYS AS IDENTITY,
    id_recorrido           integer NOT NULL,
    id_prestador_turistico integer,
    descripcion            varchar(300),
    CONSTRAINT pk_articulacion_potencial PRIMARY KEY (id_articulacion_potencial),
    CONSTRAINT ck_articulacion_potencial_origen
        CHECK (id_prestador_turistico IS NOT NULL OR descripcion IS NOT NULL),
    CONSTRAINT fk_articulacion_potencial_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_articulacion_potencial_prestador_turistico FOREIGN KEY (id_prestador_turistico)
        REFERENCES prestador_turistico (id_prestador_turistico)
);
CREATE INDEX ix_articulacion_potencial_id_recorrido
    ON articulacion_potencial (id_recorrido);

-- 11. Momentos imperdibles (3 por recorrido)
CREATE TABLE momento_destacado (
    id_momento_destacado integer GENERATED ALWAYS AS IDENTITY,
    id_recorrido         integer      NOT NULL,
    numero_orden         smallint     NOT NULL,
    descripcion          varchar(300) NOT NULL,
    CONSTRAINT pk_momento_destacado PRIMARY KEY (id_momento_destacado),
    CONSTRAINT uq_momento_destacado_recorrido_orden UNIQUE (id_recorrido, numero_orden),
    CONSTRAINT ck_momento_destacado_orden CHECK (numero_orden BETWEEN 1 AND 3),
    CONSTRAINT fk_momento_destacado_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE
);

-- FT 3. Estructura vivencial por estaciones / hitos
CREATE TABLE estacion (
    id_estacion            integer GENERATED ALWAYS AS IDENTITY,
    id_recorrido           integer      NOT NULL,
    id_tipo_estacion       smallint     NOT NULL,
    numero_orden           smallint     NOT NULL,       -- 0 = bienvenida
    nombre                 varchar(150) NOT NULL,
    minuto_inicio          smallint,
    minuto_fin             smallint,
    sector_lugar           varchar(150),
    recurso_focal          varchar(300),                -- atractivo natural o cultural
    tema_guion             text,
    tecnica_interpretativa text,
    apoyo_didactico        varchar(250),
    id_prestador_responsable integer,
    CONSTRAINT pk_estacion PRIMARY KEY (id_estacion),
    CONSTRAINT uq_estacion_recorrido_orden UNIQUE (id_recorrido, numero_orden),
    CONSTRAINT ck_estacion_orden CHECK (numero_orden >= 0),
    CONSTRAINT ck_estacion_minutos CHECK (minuto_inicio >= 0 AND minuto_fin >= minuto_inicio),
    CONSTRAINT fk_estacion_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_estacion_cat_tipo_estacion FOREIGN KEY (id_tipo_estacion)
        REFERENCES cat_tipo_estacion (id_tipo_estacion),
    CONSTRAINT fk_estacion_prestador_turistico FOREIGN KEY (id_prestador_responsable)
        REFERENCES prestador_turistico (id_prestador_turistico)
);
CREATE INDEX ix_estacion_id_prestador_responsable ON estacion (id_prestador_responsable);

-- FT 6 / Portafolio 15. Tarifas (rangos de visitantes y vigencia)
CREATE TABLE tarifa (
    id_tarifa              integer GENERATED ALWAYS AS IDENTITY,
    id_recorrido           integer       NOT NULL,
    id_tipo_tarifa         smallint      NOT NULL,
    visitantes_desde       smallint,
    visitantes_hasta       smallint,                    -- NULL = sin tope (p. ej. "> 8")
    valor_cop              numeric(12,2) NOT NULL,
    fecha_vigencia_desde   date          NOT NULL DEFAULT (now() AT TIME ZONE 'America/Bogota')::date, -- fecha de Colombia
    fecha_vigencia_hasta   date,
    CONSTRAINT pk_tarifa PRIMARY KEY (id_tarifa),
    CONSTRAINT ck_tarifa_valor CHECK (valor_cop >= 0),
    CONSTRAINT ck_tarifa_rango CHECK (visitantes_desde > 0 AND visitantes_hasta >= visitantes_desde),
    CONSTRAINT ck_tarifa_vigencia CHECK (fecha_vigencia_hasta >= fecha_vigencia_desde),
    CONSTRAINT fk_tarifa_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_tarifa_cat_tipo_tarifa FOREIGN KEY (id_tipo_tarifa)
        REFERENCES cat_tipo_tarifa (id_tipo_tarifa)
);
CREATE UNIQUE INDEX uq_tarifa_recorrido_tipo_rango_vigencia ON tarifa
    (id_recorrido, id_tipo_tarifa, COALESCE(visitantes_desde, 0), COALESCE(visitantes_hasta, 0), fecha_vigencia_desde);
CREATE INDEX ix_tarifa_id_tipo_tarifa ON tarifa (id_tipo_tarifa);

/* =====================================================================
   5. RELACIONES N:M DEL RECORRIDO CON CATÁLOGOS
   ===================================================================== */
CREATE TABLE recorrido_eje_tematico (               -- FT 1
    id_recorrido    integer  NOT NULL,
    id_eje_tematico smallint NOT NULL,
    detalle         varchar(150),                   -- especificación cuando es "Otro"
    CONSTRAINT pk_recorrido_eje_tematico PRIMARY KEY (id_recorrido, id_eje_tematico),
    CONSTRAINT fk_recorrido_eje_tematico_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_eje_tematico_cat_eje_tematico FOREIGN KEY (id_eje_tematico)
        REFERENCES cat_eje_tematico (id_eje_tematico)
);

CREATE TABLE recorrido_tipo_acceso_vial (           -- FT 1
    id_recorrido        integer  NOT NULL,
    id_tipo_acceso_vial smallint NOT NULL,
    CONSTRAINT pk_recorrido_tipo_acceso_vial PRIMARY KEY (id_recorrido, id_tipo_acceso_vial),
    CONSTRAINT fk_recorrido_tipo_acceso_vial_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_tipo_acceso_vial_cat_tipo_acceso_vial FOREIGN KEY (id_tipo_acceso_vial)
        REFERENCES cat_tipo_acceso_vial (id_tipo_acceso_vial)
);

CREATE TABLE recorrido_temporada (                  -- FT 2
    id_recorrido integer  NOT NULL,
    id_temporada smallint NOT NULL,
    CONSTRAINT pk_recorrido_temporada PRIMARY KEY (id_recorrido, id_temporada),
    CONSTRAINT fk_recorrido_temporada_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_temporada_cat_temporada FOREIGN KEY (id_temporada)
        REFERENCES cat_temporada (id_temporada)
);

CREATE TABLE recorrido_publico_objetivo (           -- FT 2
    id_recorrido        integer  NOT NULL,
    id_publico_objetivo smallint NOT NULL,
    CONSTRAINT pk_recorrido_publico_objetivo PRIMARY KEY (id_recorrido, id_publico_objetivo),
    CONSTRAINT fk_recorrido_publico_objetivo_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_publico_objetivo_cat_publico_objetivo FOREIGN KEY (id_publico_objetivo)
        REFERENCES cat_publico_objetivo (id_publico_objetivo)
);

CREATE TABLE recorrido_servicio_incluido (          -- Portafolio 13
    id_recorrido         integer  NOT NULL,
    id_servicio_incluido smallint NOT NULL,
    detalle              varchar(250),
    CONSTRAINT pk_recorrido_servicio_incluido PRIMARY KEY (id_recorrido, id_servicio_incluido),
    CONSTRAINT fk_recorrido_servicio_incluido_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_servicio_incluido_cat_servicio_incluido FOREIGN KEY (id_servicio_incluido)
        REFERENCES cat_servicio_incluido (id_servicio_incluido)
);

CREATE TABLE recorrido_perfil_talento (             -- FT 4
    id_recorrido             integer  NOT NULL,
    id_perfil_talento_humano smallint NOT NULL,
    cantidad_personas        smallint NOT NULL DEFAULT 1,
    CONSTRAINT pk_recorrido_perfil_talento PRIMARY KEY (id_recorrido, id_perfil_talento_humano),
    CONSTRAINT ck_recorrido_perfil_talento_cantidad CHECK (cantidad_personas > 0),
    CONSTRAINT fk_recorrido_perfil_talento_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_perfil_talento_cat_perfil_talento_humano FOREIGN KEY (id_perfil_talento_humano)
        REFERENCES cat_perfil_talento_humano (id_perfil_talento_humano)
);

CREATE TABLE recorrido_equipamiento (               -- FT 4
    id_recorrido    integer  NOT NULL,
    id_equipamiento smallint NOT NULL,
    detalle         varchar(200),
    CONSTRAINT pk_recorrido_equipamiento PRIMARY KEY (id_recorrido, id_equipamiento),
    CONSTRAINT fk_recorrido_equipamiento_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_equipamiento_cat_equipamiento FOREIGN KEY (id_equipamiento)
        REFERENCES cat_equipamiento (id_equipamiento)
);

/* =====================================================================
   6. GESTIÓN DEL RIESGO, SEGURIDAD Y SOSTENIBILIDAD (FT sección 5)
   ===================================================================== */
CREATE TABLE recorrido_riesgo (
    id_recorrido        integer  NOT NULL,
    id_riesgo           smallint NOT NULL,
    id_nivel_riesgo     smallint NOT NULL,
    medidas_preventivas text,
    protocolo_reaccion  text,
    CONSTRAINT pk_recorrido_riesgo PRIMARY KEY (id_recorrido, id_riesgo),
    CONSTRAINT fk_recorrido_riesgo_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_riesgo_cat_riesgo FOREIGN KEY (id_riesgo)
        REFERENCES cat_riesgo (id_riesgo),
    CONSTRAINT fk_recorrido_riesgo_cat_nivel_riesgo FOREIGN KEY (id_nivel_riesgo)
        REFERENCES cat_nivel_riesgo (id_nivel_riesgo)
);

CREATE TABLE recorrido_requisito_legal (
    id_recorrido       integer  NOT NULL,
    id_requisito_legal smallint NOT NULL,
    esta_cumplido      boolean  NOT NULL DEFAULT false,
    CONSTRAINT pk_recorrido_requisito_legal PRIMARY KEY (id_recorrido, id_requisito_legal),
    CONSTRAINT fk_recorrido_requisito_legal_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_requisito_legal_cat_requisito_legal FOREIGN KEY (id_requisito_legal)
        REFERENCES cat_requisito_legal (id_requisito_legal)
);

CREATE TABLE recorrido_sostenibilidad (
    id_recorrido               integer  NOT NULL,
    id_criterio_sostenibilidad smallint NOT NULL,
    esta_cumplido              boolean  NOT NULL DEFAULT true,
    detalle                    varchar(300),          -- p. ej. aporte directo a la conservación
    CONSTRAINT pk_recorrido_sostenibilidad PRIMARY KEY (id_recorrido, id_criterio_sostenibilidad),
    CONSTRAINT fk_recorrido_sostenibilidad_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_sostenibilidad_cat_criterio_sostenibilidad FOREIGN KEY (id_criterio_sostenibilidad)
        REFERENCES cat_criterio_sostenibilidad (id_criterio_sostenibilidad)
);

CREATE TABLE entidad_emergencia (
    id_entidad_emergencia      integer GENERATED ALWAYS AS IDENTITY,
    id_tipo_entidad_emergencia smallint     NOT NULL,
    id_municipio               integer,
    nombre                     varchar(150) NOT NULL,
    telefono                   varchar(20),
    creado_en                  timestamptz  NOT NULL DEFAULT now(),
    actualizado_en             timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT pk_entidad_emergencia PRIMARY KEY (id_entidad_emergencia),
    CONSTRAINT uq_entidad_emergencia_tipo_nombre UNIQUE (id_tipo_entidad_emergencia, nombre),
    CONSTRAINT fk_entidad_emergencia_cat_tipo_entidad_emergencia FOREIGN KEY (id_tipo_entidad_emergencia)
        REFERENCES cat_tipo_entidad_emergencia (id_tipo_entidad_emergencia),
    CONSTRAINT fk_entidad_emergencia_municipio FOREIGN KEY (id_municipio)
        REFERENCES municipio (id_municipio)
);
CREATE INDEX ix_entidad_emergencia_id_municipio ON entidad_emergencia (id_municipio);

CREATE TABLE recorrido_entidad_emergencia (         -- FT 5 directorio de emergencia
    id_recorrido          integer NOT NULL,
    id_entidad_emergencia integer NOT NULL,
    tiempo_traslado_minutos smallint,
    CONSTRAINT pk_recorrido_entidad_emergencia PRIMARY KEY (id_recorrido, id_entidad_emergencia),
    CONSTRAINT ck_recorrido_entidad_emergencia_tiempo CHECK (tiempo_traslado_minutos >= 0),
    CONSTRAINT fk_recorrido_entidad_emergencia_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_entidad_emergencia_entidad_emergencia FOREIGN KEY (id_entidad_emergencia)
        REFERENCES entidad_emergencia (id_entidad_emergencia)
);

CREATE TABLE recorrido_alistamiento (               -- FT 6 lista de chequeo
    id_recorrido         integer  NOT NULL,
    id_item_alistamiento smallint NOT NULL,
    esta_cumplido        boolean  NOT NULL DEFAULT false,
    fecha_cumplimiento   date,
    CONSTRAINT pk_recorrido_alistamiento PRIMARY KEY (id_recorrido, id_item_alistamiento),
    CONSTRAINT fk_recorrido_alistamiento_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido) ON DELETE CASCADE,
    CONSTRAINT fk_recorrido_alistamiento_cat_item_alistamiento FOREIGN KEY (id_item_alistamiento)
        REFERENCES cat_item_alistamiento (id_item_alistamiento)
);

/* =====================================================================
   7. INSTRUMENTOS Y DILIGENCIAMIENTO (encabezados, firma y validación)
   ===================================================================== */
CREATE TABLE instrumento (
    id_instrumento integer GENERATED ALWAYS AS IDENTITY,
    codigo         varchar(30)  NOT NULL,               -- FRM-POR-MV-02 / FT-TN-MV-01
    nombre         varchar(250) NOT NULL,
    version        varchar(10)  NOT NULL,
    anio_vigencia  smallint     NOT NULL,
    CONSTRAINT pk_instrumento PRIMARY KEY (id_instrumento),
    CONSTRAINT uq_instrumento_codigo_version UNIQUE (codigo, version)
);

CREATE TABLE diligenciamiento (
    id_diligenciamiento        integer GENERATED ALWAYS AS IDENTITY,
    id_instrumento             integer  NOT NULL,
    id_prestador_turistico     integer  NOT NULL,
    id_recorrido               integer,                 -- NULL en el formulario general del PST
    id_estado_diligenciamiento smallint NOT NULL,
    fecha_diligenciamiento     date     NOT NULL DEFAULT (now() AT TIME ZONE 'America/Bogota')::date,
    id_persona_elabora         integer  NOT NULL,       -- FT 6 "Elaborado por (PST)"
    id_persona_valida          integer,                 -- FT 6 "Validado por (Facilitador / OGD)"
    fecha_validacion           date,
    acepta_declaracion_veracidad boolean NOT NULL DEFAULT false,   -- Portafolio 20
    id_persona_firmante        integer,
    fecha_declaracion          date,
    creado_en                  timestamptz NOT NULL DEFAULT now(),
    actualizado_en             timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_diligenciamiento PRIMARY KEY (id_diligenciamiento),
    CONSTRAINT ck_diligenciamiento_declaracion CHECK (
        NOT acepta_declaracion_veracidad
        OR (id_persona_firmante IS NOT NULL AND fecha_declaracion IS NOT NULL)),
    CONSTRAINT ck_diligenciamiento_validacion CHECK (
        (id_persona_valida IS NULL) = (fecha_validacion IS NULL)),
    CONSTRAINT fk_diligenciamiento_instrumento FOREIGN KEY (id_instrumento)
        REFERENCES instrumento (id_instrumento),
    CONSTRAINT fk_diligenciamiento_prestador_turistico FOREIGN KEY (id_prestador_turistico)
        REFERENCES prestador_turistico (id_prestador_turistico),
    CONSTRAINT fk_diligenciamiento_recorrido FOREIGN KEY (id_recorrido)
        REFERENCES recorrido (id_recorrido),
    CONSTRAINT fk_diligenciamiento_cat_estado_diligenciamiento FOREIGN KEY (id_estado_diligenciamiento)
        REFERENCES cat_estado_diligenciamiento (id_estado_diligenciamiento),
    CONSTRAINT fk_diligenciamiento_persona_elabora FOREIGN KEY (id_persona_elabora)
        REFERENCES persona (id_persona),
    CONSTRAINT fk_diligenciamiento_persona_valida FOREIGN KEY (id_persona_valida)
        REFERENCES persona (id_persona),
    CONSTRAINT fk_diligenciamiento_persona_firmante FOREIGN KEY (id_persona_firmante)
        REFERENCES persona (id_persona)
);
CREATE INDEX ix_diligenciamiento_id_instrumento ON diligenciamiento (id_instrumento);
CREATE INDEX ix_diligenciamiento_id_prestador_turistico ON diligenciamiento (id_prestador_turistico);
CREATE INDEX ix_diligenciamiento_id_recorrido ON diligenciamiento (id_recorrido);
CREATE INDEX ix_diligenciamiento_id_estado_diligenciamiento ON diligenciamiento (id_estado_diligenciamiento);

/* =====================================================================
   7b. VALIDACIONES DE COHERENCIA TERRITORIAL (agregado para Supabase)
   El corregimiento y la vereda deben pertenecer al municipio indicado.
   ===================================================================== */
CREATE OR REPLACE FUNCTION fn_validar_ubicacion_prestador() RETURNS trigger AS $$
BEGIN
    IF NEW.id_corregimiento IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM corregimiento c
         WHERE c.id_corregimiento = NEW.id_corregimiento
           AND c.id_municipio = NEW.id_municipio) THEN
        RAISE EXCEPTION 'El corregimiento % no pertenece al municipio %',
            NEW.id_corregimiento, NEW.id_municipio;
    END IF;
    IF NEW.id_vereda IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM vereda v
         WHERE v.id_vereda = NEW.id_vereda
           AND v.id_municipio = NEW.id_municipio
           AND (NEW.id_corregimiento IS NULL OR v.id_corregimiento IS NULL
                OR v.id_corregimiento = NEW.id_corregimiento)) THEN
        RAISE EXCEPTION 'La vereda % no pertenece al municipio % o al corregimiento indicado',
            NEW.id_vereda, NEW.id_municipio;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SET search_path = turismo;

CREATE TRIGGER trg_prestador_turistico_validar_ubicacion
    BEFORE INSERT OR UPDATE ON prestador_turistico
    FOR EACH ROW EXECUTE FUNCTION fn_validar_ubicacion_prestador();

CREATE OR REPLACE FUNCTION fn_validar_corregimiento_vereda() RETURNS trigger AS $$
BEGIN
    IF NEW.id_corregimiento IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM corregimiento c
         WHERE c.id_corregimiento = NEW.id_corregimiento
           AND c.id_municipio = NEW.id_municipio) THEN
        RAISE EXCEPTION 'El corregimiento % no pertenece al municipio % de la vereda',
            NEW.id_corregimiento, NEW.id_municipio;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SET search_path = turismo;

CREATE TRIGGER trg_vereda_validar_corregimiento
    BEFORE INSERT OR UPDATE ON vereda
    FOR EACH ROW EXECUTE FUNCTION fn_validar_corregimiento_vereda();

/* =====================================================================
   8. TRIGGERS DE AUDITORÍA (todas las tablas con columna actualizado_en)
   ===================================================================== */
DO $$
DECLARE t text;
BEGIN
    FOR t IN SELECT table_name FROM information_schema.columns
              WHERE table_schema = 'turismo' AND column_name = 'actualizado_en'
    LOOP
        EXECUTE format('CREATE TRIGGER trg_%I_actualizar_fecha BEFORE UPDATE ON %I
                        FOR EACH ROW EXECUTE FUNCTION fn_actualizar_fecha_modificacion()', t, t);
    END LOOP;
END $$;

/* =====================================================================
   8b. ÍNDICES SOBRE CLAVES FORÁNEAS (PostgreSQL no los crea automáticamente)
   Crea ix_<tabla>_<columna> para toda FK cuya primera columna no esté ya
   cubierta por el inicio de otro índice o clave.
   ===================================================================== */
DO $$
DECLARE f record;
BEGIN
    FOR f IN
        SELECT c.conrelid::regclass::text AS tabla, a.attname AS columna
          FROM pg_constraint c
          JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
         WHERE c.contype = 'f'
           AND c.connamespace = 'turismo'::regnamespace
           AND NOT EXISTS (SELECT 1 FROM pg_index i
                            WHERE i.indrelid = c.conrelid AND i.indkey[0] = c.conkey[1])
    LOOP
        EXECUTE format('CREATE INDEX %I ON %s (%I)',
                       'ix_' || regexp_replace(f.tabla, '^turismo\.', '') || '_' || f.columna,
                       f.tabla, f.columna);
    END LOOP;
END $$;

/* =====================================================================
   9. DATOS SEMILLA DE CATÁLOGOS
   ===================================================================== */
INSERT INTO cat_tipo_canal_contacto (codigo, nombre) VALUES
 ('WHATSAPP','WhatsApp'),('TELEFONO','Teléfono'),('CORREO','Correo electrónico'),
 ('INSTAGRAM','Instagram'),('FACEBOOK','Facebook'),('SITIO_WEB','Sitio web');

INSERT INTO cat_tipo_respaldo (codigo, nombre) VALUES
 ('RNT','Registro Nacional de Turismo (RNT)'),
 ('CAMARA_COMERCIO','Cámara de Comercio'),
 ('AVAL_NEGOCIO_VERDE','Aval Negocio Verde'),
 ('TARJETA_GUIA','Tarjeta Guía'),
 ('ASOCIACION_RED','Asociación / Red comunitaria');

INSERT INTO cat_servicio_complementario (codigo, nombre) VALUES
 ('ALIMENTACION_TRADICIONAL','Alimentación tradicional (desayunos, almuerzos, fiambres)'),
 ('ALOJAMIENTO_RURAL','Alojamiento rural / Posada'),
 ('TRANSPORTE_RURAL_FLUVIAL','Transporte rural / Fluvial'),
 ('ARTESANIAS_PRODUCTOS','Venta de artesanías o productos agroecológicos transformados'),
 ('TALLERES_VIVENCIALES','Talleres vivenciales (siembra, cocina, avistamiento)'),
 ('ALQUILER_EQUIPOS_ESPACIOS','Alquiler de equipos / espacios');

INSERT INTO cat_tipo_foto (codigo, nombre) VALUES
 ('PAISAJE','Paisaje / ecosistema Madrevieja Videles'),
 ('TURISTAS','Turistas viviendo la experiencia'),
 ('GUIA_ANFITRIONES','Guía / equipo anfitrión en acción'),
 ('GASTRONOMIA_PRODUCTOS','Gastronomía / productos locales');

INSERT INTO cat_estado_diligenciamiento (codigo, nombre) VALUES
 ('BORRADOR','Borrador'),('DILIGENCIADO','Diligenciado'),('VALIDADO','Validado');

INSERT INTO cat_modalidad_recorrido (codigo, nombre, descripcion) VALUES
 ('INDIVIDUAL','Recorrido individual','Un solo PST'),
 ('ARTICULADO','Recorrido articulado / en red','Varios PST integrados en la ruta');

INSERT INTO cat_estado_recorrido (codigo, nombre) VALUES
 ('BORRADOR','Borrador'),('VALIDADO','Validado'),('PUBLICADO','Publicado'),('INACTIVO','Inactivo');

INSERT INTO cat_eje_tematico (codigo, nombre) VALUES
 ('AVITURISMO','Aviturismo y observación de fauna'),
 ('SENDERISMO_INTERPRETATIVO','Senderismo interpretativo terrestre'),
 ('RECORRIDO_ACUATICO','Recorrido acuático / navegación artesanal'),
 ('AGROTURISMO','Agroturismo y soberanía alimentaria'),
 ('MEMORIA_BIOCULTURAL','Memoria biocultural y saberes locales'),
 ('FOTOGRAFIA_BIENESTAR','Fotografía de naturaleza / Bienestar'),
 ('OTRO','Otro');

INSERT INTO cat_tipo_acceso_vial (codigo, nombre) VALUES
 ('PAVIMENTADO','Pavimentado'),('DESTAPADO','Destapado'),('FLUVIAL','Fluvial');

INSERT INTO cat_nivel_dificultad (codigo, nombre, descripcion) VALUES
 ('BAJO','Nivel 1 - Bajo','Familiar / terreno plano, sin exigencia técnica'),
 ('MODERADO','Nivel 2 - Moderado','Caminata continua, terreno irregular o húmedo, requiere condición física básica'),
 ('MEDIO_ALTO','Nivel 3 - Medio-Alto','Pendientes, barro, trayectos largos o navegación activa; requiere buen estado físico');

INSERT INTO cat_temporada (codigo, nombre) VALUES
 ('TODO_ANIO','Todo el año'),('SECA','Temporada seca'),
 ('LLUVIAS','Temporada de lluvias (con ajustes operativos)');

INSERT INTO cat_publico_objetivo (codigo, nombre) VALUES
 ('FAMILIAS','Familias'),('OBSERVADORES_AVES','Observadores de aves'),
 ('ACADEMIA','Investigadores / Academia'),('CORPORATIVO','Turismo corporativo');

INSERT INTO cat_servicio_incluido (codigo, nombre) VALUES
 ('GUIANZA','Guianza especializada / interpretación'),
 ('ALIMENTACION','Refrigerio / Almuerzo típico'),
 ('HIDRATACION','Hidratación'),
 ('SEGURO_ASISTENCIA','Seguro de asistencia médica'),
 ('EQUIPO_ESPECIALIZADO','Equipo especializado (binoculares / chaleco)'),
 ('TRANSPORTE_LOCAL','Transporte local'),
 ('APORTE_AMBIENTAL','Aporte ambiental al humedal'),
 ('OTRO','Otro');

INSERT INTO cat_perfil_talento_humano (codigo, nombre) VALUES
 ('GUIA_PROFESIONAL','Guía profesional de turismo (Tarjeta Profesional)'),
 ('INTERPRETE_AMBIENTAL','Intérprete ambiental / Baquiano local certificado'),
 ('AUXILIAR_RESCATISTA','Auxiliar de apoyo / Rescatista'),
 ('ANFITRION_ARTESANO','Anfitrión gastronómico / Artesano');

INSERT INTO cat_equipamiento (codigo, nombre) VALUES
 ('CHALECO_SALVAVIDAS','Chalecos salvavidas certificados'),
 ('BINOCULARES','Binoculares'),
 ('BASTONES_MARCHA','Bastones de marcha'),
 ('BOTIQUIN','Botiquín de primeros auxilios'),
 ('RADIO_SATELITAL','Radio de comunicación / Teléfono satelital'),
 ('HIDRATACION_REFRIGERIO','Hidratación / Refrigerio local'),
 ('OTRO','Otro');

INSERT INTO cat_tipo_estacion (codigo, nombre) VALUES
 ('BIENVENIDA','Bienvenida'),('INTERMEDIA','Estación intermedia'),('CIERRE','Cierre');

INSERT INTO cat_categoria_riesgo (codigo, nombre) VALUES
 ('NATURAL','Natural'),('OPERATIVO','Operativo'),('MEDICO','Médico');

INSERT INTO cat_nivel_riesgo (codigo, nombre) VALUES
 ('ALTO','Alto'),('MEDIO','Medio'),('BAJO','Bajo');

INSERT INTO cat_riesgo (id_categoria_riesgo, codigo, nombre, medida_preventiva_sugerida, protocolo_reaccion_sugerido)
SELECT c.id_categoria_riesgo, v.codigo, v.nombre, v.medida, v.protocolo
FROM (VALUES
 ('NATURAL','CRECIENTE_TORMENTA','Creciente súbita, lluvias intensas o tormenta eléctrica',
  'Monitoreo climático previo (IDEAM), definir rutas alternas y puntos seguros techados.',
  'Suspensión inmediata de actividad acuática/sendero, evacuación a punto seguro y conteo de grupo.'),
 ('OPERATIVO','CAIDAS_INMERSION','Caídas, resbalones, torceduras o inmersión en agua',
  'Charla de seguridad inicial, uso obligatorio de chaleco en agua y calzado adecuado.',
  'Atención primaria con botiquín, inmovilización, activación de póliza y traslado al centro de salud.'),
 ('MEDICO','PICADURAS_ALERGIAS','Picaduras de insectos, mordeduras de ofidios o alergias',
  'Ficha médica previa del turista, transitar solo por senderos demarcados, uso de polainas.',
  'Identificación sin manipular el animal, estabilización del paciente y remisión urgente a urgencias.'),
 ('OPERATIVO','EXTRAVIO_FALLA_EMBARCACION','Extravío de participante o falla en embarcación',
  'Conteo permanente, guía de cierre (rastrillo), revisión previa de embarcaciones y remos.',
  'Activación de protocolo de búsqueda en último punto visto, comunicación radial y apoyo comunitario.')
) AS v(categoria, codigo, nombre, medida, protocolo)
JOIN cat_categoria_riesgo c ON c.codigo = v.categoria;

INSERT INTO cat_requisito_legal (codigo, nombre) VALUES
 ('POLIZA_ACCIDENTES','Póliza de seguro de accidentes personales vigente'),
 ('RNT_ACTIVO','Registro Nacional de Turismo (RNT) activo'),
 ('CONSENTIMIENTO_INFORMADO','Consentimiento informado y exoneración firmado por visitante'),
 ('PLAN_CONTINGENCIA','Plan de contingencia articulado con Bomberos/Defensa Civil');

INSERT INTO cat_criterio_sostenibilidad (codigo, nombre) VALUES
 ('CERO_PLASTICOS','Cero plásticos de un solo uso'),
 ('RETORNO_RESIDUOS','Retorno del 100 % de residuos sólidos'),
 ('NO_EXTRACCION','Prohibición de extracción de flora/fauna'),
 ('DISTANCIA_FAUNA','Respeto de distancias mínimas de avistamiento sin perturbar fauna'),
 ('COMPRA_LOCAL','Compra de insumos a productores locales'),
 ('APORTE_CONSERVACION','Contribución directa a la conservación de la Madrevieja Videles');

INSERT INTO cat_item_alistamiento (codigo, nombre) VALUES
 ('FICHA_TECNICA','Ficha técnica diligenciada'),
 ('GUION_INTERPRETATIVO','Guion interpretativo redactado'),
 ('PROTOCOLO_RIESGO','Protocolo de operación y riesgo documentado'),
 ('MATRIZ_COSTOS','Matriz de costos y tarifas validada'),
 ('PIEZAS_GRAFICAS','Piezas gráficas / fotografías de alta calidad para portafolio');

INSERT INTO cat_tipo_tarifa (codigo, nombre) VALUES
 ('PUBLICO_POR_PERSONA','Tarifa por persona (según tamaño de grupo)'),
 ('GRUPO_ESPECIAL','Tarifa especial grupos / colegios / agencias'),
 ('NETA_OPERADOR','Tarifa neta operador / agencia');

INSERT INTO cat_tipo_entidad_emergencia (codigo, nombre) VALUES
 ('SALUD','Centro de salud / Hospital'),
 ('BOMBEROS_DEFENSA_CIVIL','Bomberos / Defensa Civil'),
 ('POLICIA','Policía de Turismo / Ambiental');

INSERT INTO instrumento (codigo, nombre, version, anio_vigencia) VALUES
 ('FRM-POR-MV-02','Formulario de recolección de información para diseño de portafolio de recorridos turísticos','1.0',2026),
 ('FT-TN-MV-01','Ficha técnica de diseño y estandarización de recorridos turísticos','1.0',2026);

/* =====================================================================
   9b. DATOS TERRITORIALES BASE (agregado; códigos DANE)
   La Madrevieja Videles está en Guacarí, Valle del Cauca. Agregue más
   municipios, corregimientos y veredas según el territorio de trabajo.
   ===================================================================== */
INSERT INTO departamento (codigo_dane, nombre) VALUES ('76', 'Valle del Cauca');

INSERT INTO municipio (id_departamento, codigo_dane, nombre)
SELECT id_departamento, '76318', 'Guacarí' FROM departamento WHERE codigo_dane = '76';

/* =====================================================================
   10. VISTAS
   ===================================================================== */
CREATE VIEW vw_portafolio_recorrido WITH (security_invoker = true) AS
SELECT r.id_recorrido,
       r.nombre_comercial        AS recorrido,
       r.eslogan,
       m.nombre                  AS modalidad,
       p.nombre_comercial        AS prestador_lider,
       c.duracion_minutos,
       d.nombre                  AS nivel_dificultad,
       c.cantidad_minima_visitantes,
       c.cantidad_maxima_visitantes,
       u.punto_encuentro,
       (SELECT min(t.valor_cop)
          FROM tarifa t
          JOIN cat_tipo_tarifa tt ON tt.id_tipo_tarifa = t.id_tipo_tarifa
         WHERE t.id_recorrido = r.id_recorrido
           AND tt.codigo = 'PUBLICO_POR_PERSONA') AS tarifa_desde_cop,
       e.nombre                  AS estado
FROM recorrido r
JOIN cat_modalidad_recorrido m ON m.id_modalidad_recorrido = r.id_modalidad_recorrido
JOIN cat_estado_recorrido e    ON e.id_estado_recorrido    = r.id_estado_recorrido
JOIN prestador_turistico p     ON p.id_prestador_turistico = r.id_prestador_lider
LEFT JOIN recorrido_caracterizacion c ON c.id_recorrido    = r.id_recorrido
LEFT JOIN cat_nivel_dificultad d      ON d.id_nivel_dificultad = c.id_nivel_dificultad
LEFT JOIN recorrido_ubicacion u       ON u.id_recorrido    = r.id_recorrido;

CREATE VIEW vw_avance_alistamiento WITH (security_invoker = true) AS
SELECT r.id_recorrido,
       r.nombre_comercial AS recorrido,
       count(a.id_item_alistamiento) FILTER (WHERE a.esta_cumplido) AS items_cumplidos,
       (SELECT count(*) FROM cat_item_alistamiento WHERE esta_activo) AS items_totales
FROM recorrido r
LEFT JOIN recorrido_alistamiento a ON a.id_recorrido = r.id_recorrido
GROUP BY r.id_recorrido, r.nombre_comercial;

/* =====================================================================
   11. DOCUMENTACIÓN EN EL CATÁLOGO DEL SISTEMA
   ===================================================================== */
COMMENT ON TABLE persona IS 'Personas naturales: representantes, quienes elaboran, validan o firman.';
COMMENT ON TABLE prestador_turistico IS 'Prestador de Servicios Turísticos (PST) comunitario o de red de negocios verdes.';
COMMENT ON TABLE canal_contacto IS 'Canales de contacto y reservas del PST (WhatsApp, teléfono, correo, redes, web).';
COMMENT ON TABLE prestador_respaldo IS 'Formalización del PST: RNT, Cámara de Comercio, Aval Negocio Verde, Tarjeta Guía, Asociación.';
COMMENT ON TABLE oferta_complementaria IS 'Servicios complementarios que el PST puede empaquetar.';
COMMENT ON TABLE banco_fotografico IS 'Fotografías entregadas por el PST para diagramar el portafolio, por tipo.';
COMMENT ON TABLE recorrido IS 'Recorrido o experiencia turística (identificación y narrativa comercial).';
COMMENT ON TABLE recorrido_ubicacion IS '1:1 con recorrido. Punto de encuentro, inicio, finalización y coordenadas.';
COMMENT ON TABLE recorrido_caracterizacion IS '1:1 con recorrido. Duración, distancia, altimetría, dificultad y capacidad de carga.';
COMMENT ON TABLE recorrido_condicion_comercial IS '1:1 con recorrido. Exclusiones, recomendaciones, anticipo y políticas de reserva.';
COMMENT ON TABLE recorrido_prestador_aliado IS 'PST aliados que participan en un recorrido articulado (el líder está en recorrido.id_prestador_lider).';
COMMENT ON TABLE articulacion_potencial IS 'Prestadores o servicios con los que el recorrido podría articularse para un paquete de día completo.';
COMMENT ON TABLE momento_destacado IS 'Los tres momentos imperdibles de la experiencia.';
COMMENT ON TABLE estacion IS 'Estaciones o hitos del guion interpretativo del recorrido.';
COMMENT ON TABLE tarifa IS 'Tarifas en COP por tipo, rango de visitantes y vigencia.';
COMMENT ON TABLE entidad_emergencia IS 'Entidades de salud, socorro y seguridad reutilizables entre recorridos.';
COMMENT ON TABLE instrumento IS 'Instrumentos de captura: formularios y fichas con código y versión.';
COMMENT ON TABLE diligenciamiento IS 'Instancia diligenciada de un instrumento: estado, quién elaboró, validó y firmó la declaración de veracidad.';

COMMENT ON SCHEMA turismo IS 'Turismo de naturaleza y negocios verdes - Madrevieja Videles (modelo v2 adaptado a Supabase).';
COMMENT ON FUNCTION fn_validar_ubicacion_prestador() IS 'Verifica que el corregimiento y la vereda del PST pertenezcan a su municipio.';
COMMENT ON FUNCTION fn_validar_corregimiento_vereda() IS 'Verifica que el corregimiento de una vereda pertenezca al mismo municipio.';

/* =====================================================================
   12. SEGURIDAD PARA SUPABASE: PERMISOS Y SEGURIDAD POR FILAS (RLS)
   - anon          : visitante sin sesión (clave "anon" / publishable).
   - authenticated : usuario que inició sesión con Supabase Auth.
   - service_role  : backend con la clave secreta (Supabase omite RLS).
   El SQL Editor y el Table Editor usan el rol postgres (dueño), por eso ven todo.
   ===================================================================== */
GRANT USAGE ON SCHEMA turismo TO anon, authenticated, service_role;

GRANT SELECT ON ALL TABLES IN SCHEMA turismo TO anon;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA turismo TO authenticated;
GRANT ALL ON ALL TABLES IN SCHEMA turismo TO service_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA turismo TO authenticated, service_role;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA turismo TO anon, authenticated, service_role;

-- Las tablas que se creen después en este esquema reciben los mismos permisos.
ALTER DEFAULT PRIVILEGES IN SCHEMA turismo GRANT SELECT ON TABLES TO anon;
ALTER DEFAULT PRIVILEGES IN SCHEMA turismo GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA turismo GRANT ALL ON TABLES TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA turismo GRANT USAGE, SELECT ON SEQUENCES TO authenticated, service_role;

DO $$
DECLARE t text;
BEGIN
    -- 12.1 RLS activo en TODAS las tablas + acceso completo para usuarios autenticados
    FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'turismo' ORDER BY tablename
    LOOP
        EXECUTE format('ALTER TABLE turismo.%I ENABLE ROW LEVEL SECURITY', t);
        EXECUTE format('CREATE POLICY %I ON turismo.%I FOR ALL TO authenticated USING (true) WITH CHECK (true)',
                       'pol_' || t || '_autenticado', t);
    END LOOP;

    -- 12.2 Lectura pública: catálogos, división territorial y entidades de emergencia
    FOR t IN SELECT tablename FROM pg_tables
              WHERE schemaname = 'turismo'
                AND (tablename LIKE 'cat\_%'
                     OR tablename IN ('departamento', 'municipio', 'corregimiento', 'vereda', 'entidad_emergencia'))
    LOOP
        EXECUTE format('CREATE POLICY %I ON turismo.%I FOR SELECT TO anon USING (true)',
                       'pol_' || t || '_lectura_publica', t);
    END LOOP;

    -- 12.3 Información comercial de un recorrido: pública solo si el recorrido está PUBLICADO
    --      (la política de "recorrido" ya filtra los publicados, por eso basta con que exista)
    FOREACH t IN ARRAY ARRAY[
        'recorrido_ubicacion', 'recorrido_caracterizacion', 'recorrido_condicion_comercial',
        'recorrido_prestador_aliado', 'momento_destacado', 'estacion', 'tarifa',
        'recorrido_eje_tematico', 'recorrido_tipo_acceso_vial', 'recorrido_temporada',
        'recorrido_publico_objetivo', 'recorrido_servicio_incluido', 'recorrido_perfil_talento',
        'recorrido_equipamiento', 'recorrido_sostenibilidad', 'recorrido_entidad_emergencia']
    LOOP
        EXECUTE format('CREATE POLICY %I ON turismo.%I FOR SELECT TO anon USING (EXISTS (
                            SELECT 1 FROM turismo.recorrido r WHERE r.id_recorrido = %I.id_recorrido))',
                       'pol_' || t || '_lectura_publica', t, t);
    END LOOP;

    -- 12.4 Canales y servicios complementarios: públicos si el prestador está activo
    FOREACH t IN ARRAY ARRAY['canal_contacto', 'oferta_complementaria']
    LOOP
        EXECUTE format('CREATE POLICY %I ON turismo.%I FOR SELECT TO anon USING (EXISTS (
                            SELECT 1 FROM turismo.prestador_turistico p
                             WHERE p.id_prestador_turistico = %I.id_prestador_turistico))',
                       'pol_' || t || '_lectura_publica', t, t);
    END LOOP;
END $$;

CREATE POLICY pol_recorrido_lectura_publica ON recorrido FOR SELECT TO anon
    USING (id_estado_recorrido IN (SELECT e.id_estado_recorrido
                                     FROM cat_estado_recorrido e
                                    WHERE e.codigo = 'PUBLICADO'));

CREATE POLICY pol_prestador_turistico_lectura_publica ON prestador_turistico FOR SELECT TO anon
    USING (esta_activo);

-- Quedan PRIVADAS para anon (solo autenticados y backend): persona, prestador_respaldo,
-- banco_fotografico, articulacion_potencial, recorrido_riesgo, recorrido_requisito_legal,
-- recorrido_alistamiento, instrumento y diligenciamiento.

/* =====================================================================
   13. DATOS DE PRUEBA (OPCIONAL) - llenan las 58 tablas con un caso completo
   Todos los nombres llevan "(prueba)"; documentos y teléfonos son ficticios.
   ===================================================================== */
INSERT INTO persona (nombre_completo, numero_documento) VALUES
 ('María Fernanda Ospina (prueba)', '1000000001'),
 ('Carlos Andrés Rentería (prueba)', '1000000002'),
 ('Laura Valencia - facilitadora OGD (prueba)', '1000000003');

INSERT INTO corregimiento (id_municipio, nombre)
SELECT id_municipio, 'Corregimiento de prueba' FROM municipio WHERE codigo_dane = '76318';

INSERT INTO vereda (id_municipio, id_corregimiento, nombre)
SELECT c.id_municipio, c.id_corregimiento, 'Vereda de prueba'
  FROM corregimiento c WHERE c.nombre = 'Corregimiento de prueba';

INSERT INTO prestador_turistico (numero_registro, nombre_comercial, id_persona_representante,
       cargo_representante, id_municipio, id_corregimiento, id_vereda, historia_emprendimiento,
       propuesta_valor, tiene_logo_alta_resolucion, colores_marca, autoriza_uso_imagen)
SELECT v.registro, v.nombre, p.id_persona, v.cargo, ve.id_municipio, ve.id_corregimiento, ve.id_vereda,
       v.historia, v.propuesta, v.logo, v.colores, true
FROM (VALUES
 ('RNT-PRUEBA-001', 'Ecoturismo Videles (prueba)', '1000000001', 'Representante legal',
  'Familia campesina que desde 2015 guía recorridos de avistamiento de aves en la madrevieja.',
  'Navegación artesanal al amanecer con guías nacidos en el humedal.', true, 'Verde humedal y azul agua'),
 ('RNT-PRUEBA-002', 'Sabores del Humedal (prueba)', '1000000002', 'Propietario',
  'Cocina tradicional vallecaucana con productos de la huerta familiar.',
  'Desayunos típicos con ingredientes agroecológicos de la vereda.', false, NULL)
) AS v(registro, nombre, documento, cargo, historia, propuesta, logo, colores)
JOIN persona p ON p.numero_documento = v.documento
CROSS JOIN vereda ve
WHERE ve.nombre = 'Vereda de prueba';

INSERT INTO canal_contacto (id_prestador_turistico, id_tipo_canal_contacto, valor, es_principal)
SELECT pt.id_prestador_turistico, tc.id_tipo_canal_contacto, v.valor, v.principal
FROM (VALUES
 ('RNT-PRUEBA-001', 'WHATSAPP',  '573000000001', true),
 ('RNT-PRUEBA-001', 'CORREO',    'ecoturismo.videles@example.com', true),
 ('RNT-PRUEBA-001', 'INSTAGRAM', '@ecoturismo.videles.prueba', false),
 ('RNT-PRUEBA-002', 'WHATSAPP',  '573000000002', true)
) AS v(registro, tipo, valor, principal)
JOIN prestador_turistico pt ON pt.numero_registro = v.registro
JOIN cat_tipo_canal_contacto tc ON tc.codigo = v.tipo;

INSERT INTO prestador_respaldo (id_prestador_turistico, id_tipo_respaldo, identificador, entidad_emisora, fecha_vencimiento)
SELECT pt.id_prestador_turistico, tr.id_tipo_respaldo, v.identificador, v.entidad, v.vence
FROM (VALUES
 ('RNT-PRUEBA-001', 'RNT',                'RNT-PRUEBA-001',  'MinCIT (prueba)',             '2027-03-31'::date),
 ('RNT-PRUEBA-001', 'AVAL_NEGOCIO_VERDE', 'AVAL-PRUEBA-01',  'Autoridad ambiental (prueba)', '2027-12-31'::date),
 ('RNT-PRUEBA-001', 'TARJETA_GUIA',       'TG-PRUEBA-0001',  'MinCIT (prueba)',             NULL),
 ('RNT-PRUEBA-002', 'CAMARA_COMERCIO',    'MAT-PRUEBA-0002', 'Cámara de Comercio (prueba)', '2027-03-31'::date)
) AS v(registro, tipo, identificador, entidad, vence)
JOIN prestador_turistico pt ON pt.numero_registro = v.registro
JOIN cat_tipo_respaldo tr ON tr.codigo = v.tipo;

INSERT INTO oferta_complementaria (id_prestador_turistico, id_servicio_complementario, detalle)
SELECT pt.id_prestador_turistico, sc.id_servicio_complementario, v.detalle
FROM (VALUES
 ('RNT-PRUEBA-001', 'TRANSPORTE_RURAL_FLUVIAL', 'Canoas artesanales para 6 personas'),
 ('RNT-PRUEBA-002', 'ALIMENTACION_TRADICIONAL', 'Desayuno típico y fiambres'),
 ('RNT-PRUEBA-002', 'ARTESANIAS_PRODUCTOS',     'Mermeladas y café de la vereda')
) AS v(registro, servicio, detalle)
JOIN prestador_turistico pt ON pt.numero_registro = v.registro
JOIN cat_servicio_complementario sc ON sc.codigo = v.servicio;

INSERT INTO banco_fotografico (id_prestador_turistico, id_tipo_foto, cantidad_fotos)
SELECT pt.id_prestador_turistico, tf.id_tipo_foto, v.cantidad
FROM (VALUES
 ('RNT-PRUEBA-001', 'PAISAJE', 12), ('RNT-PRUEBA-001', 'TURISTAS', 8),
 ('RNT-PRUEBA-001', 'GUIA_ANFITRIONES', 5), ('RNT-PRUEBA-002', 'GASTRONOMIA_PRODUCTOS', 6)
) AS v(registro, tipo, cantidad)
JOIN prestador_turistico pt ON pt.numero_registro = v.registro
JOIN cat_tipo_foto tf ON tf.codigo = v.tipo;

-- Recorrido 1: articulado y PUBLICADO (visible para visitantes)
INSERT INTO recorrido (nombre_comercial, eslogan, id_modalidad_recorrido, id_estado_recorrido,
       id_prestador_lider, descripcion_experiencia, relato_central)
SELECT 'Amanecer en la Madrevieja (prueba)', 'Despierta con las aves del humedal',
       mo.id_modalidad_recorrido, es.id_estado_recorrido, pt.id_prestador_turistico,
       'Navegación en canoa al amanecer, avistamiento de aves y desayuno típico con la comunidad.',
       'La madrevieja es la memoria del río: un ecosistema que la comunidad protege y que nos protege.'
FROM cat_modalidad_recorrido mo, cat_estado_recorrido es, prestador_turistico pt
WHERE mo.codigo = 'ARTICULADO' AND es.codigo = 'PUBLICADO' AND pt.numero_registro = 'RNT-PRUEBA-001';

-- Recorrido 2: individual en BORRADOR (los visitantes NO lo ven por RLS)
INSERT INTO recorrido (nombre_comercial, eslogan, id_modalidad_recorrido, id_estado_recorrido, id_prestador_lider)
SELECT 'Sendero de los Guaduales (prueba)', 'Caminata corta para toda la familia',
       mo.id_modalidad_recorrido, es.id_estado_recorrido, pt.id_prestador_turistico
FROM cat_modalidad_recorrido mo, cat_estado_recorrido es, prestador_turistico pt
WHERE mo.codigo = 'INDIVIDUAL' AND es.codigo = 'BORRADOR' AND pt.numero_registro = 'RNT-PRUEBA-002';

INSERT INTO recorrido_ubicacion (id_recorrido, punto_encuentro, punto_inicio, punto_finalizacion, latitud_inicio, longitud_inicio)
SELECT id_recorrido, 'Parque principal de Guacarí (prueba)', 'Muelle comunitario de la madrevieja',
       'Kiosco de Sabores del Humedal', 3.763000, -76.333000
FROM recorrido WHERE nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO recorrido_caracterizacion (id_recorrido, duracion_minutos, distancia_km, altitud_minima_msnm,
       altitud_maxima_msnm, desnivel_m, id_nivel_dificultad, cantidad_minima_visitantes,
       cantidad_maxima_visitantes, visitantes_por_guia, hora_inicio_recomendada, hora_fin_recomendada,
       edad_minima_anios, restricciones_medicas, accesibilidad_universal, indumentaria_obligatoria)
SELECT r.id_recorrido, v.duracion, v.distancia, v.alt_min, v.alt_max, v.desnivel, d.id_nivel_dificultad,
       v.minimo, v.maximo, v.por_guia, v.inicio, v.fin, v.edad, v.restricciones, v.accesibilidad, v.indumentaria
FROM (VALUES
 ('Amanecer en la Madrevieja (prueba)', 180, 4.5, 950, 970, 20, 'MODERADO', 4, 16, 8,
  '05:30'::time, '08:30'::time, 8, 'No recomendado con problemas cardíacos o fobia al agua.',
  'Acceso parcial: el muelle no es apto para silla de ruedas.',
  'Ropa de colores neutros, gorra, repelente biodegradable y calzado que se pueda mojar.'),
 ('Sendero de los Guaduales (prueba)', 90, 2.0, 950, 955, 5, 'BAJO', 2, 10, 10,
  '08:00'::time, '11:00'::time, 4, NULL, 'Sendero plano en su mayor parte.', 'Calzado cerrado.')
) AS v(nombre, duracion, distancia, alt_min, alt_max, desnivel, nivel, minimo, maximo, por_guia,
       inicio, fin, edad, restricciones, accesibilidad, indumentaria)
JOIN recorrido r ON r.nombre_comercial = v.nombre
JOIN cat_nivel_dificultad d ON d.codigo = v.nivel;

INSERT INTO recorrido_condicion_comercial (id_recorrido, servicios_no_incluidos, recomendaciones_visitante,
       porcentaje_anticipo, dias_anticipacion_reserva, permite_reprogramacion_clima,
       porcentaje_comision_aliados, politica_reserva_cancelacion)
SELECT id_recorrido, 'Transporte hasta Guacarí y gastos personales.',
       'Llegar 15 minutos antes, llevar binoculares si tiene y no usar perfume.',
       50, 3, true, 10,
       'Reserva con el 50 % de anticipo. Cancelación sin costo hasta 48 horas antes; por clima se reprograma.'
FROM recorrido WHERE nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO recorrido_prestador_aliado (id_recorrido, id_prestador_turistico, rol_servicio)
SELECT r.id_recorrido, pt.id_prestador_turistico, 'Desayuno típico al finalizar la navegación'
FROM recorrido r, prestador_turistico pt
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)' AND pt.numero_registro = 'RNT-PRUEBA-002';

INSERT INTO articulacion_potencial (id_recorrido, id_prestador_turistico, descripcion)
SELECT r.id_recorrido, v.prestador, v.descripcion
FROM recorrido r
CROSS JOIN (VALUES
 ((SELECT id_prestador_turistico FROM prestador_turistico WHERE numero_registro = 'RNT-PRUEBA-002'),
  'Almuerzo y taller de cocina para completar un día entero'),
 (NULL::integer, 'Visita a una huerta agroecológica vecina')
) AS v(prestador, descripcion)
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO momento_destacado (id_recorrido, numero_orden, descripcion)
SELECT r.id_recorrido, v.orden, v.descripcion
FROM recorrido r
CROSS JOIN (VALUES
 (1, 'Ver salir el sol sobre el espejo de agua desde la canoa'),
 (2, 'Avistar garzas, martín pescador y el chavarrí en su hábitat'),
 (3, 'Compartir el desayuno típico con la familia anfitriona')
) AS v(orden, descripcion)
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO estacion (id_recorrido, id_tipo_estacion, numero_orden, nombre, minuto_inicio, minuto_fin,
       sector_lugar, recurso_focal, tema_guion, tecnica_interpretativa, apoyo_didactico, id_prestador_responsable)
SELECT r.id_recorrido, te.id_tipo_estacion, v.orden, v.nombre, v.inicio, v.fin, v.sector, v.recurso,
       v.tema, v.tecnica, v.apoyo, pt.id_prestador_turistico
FROM (VALUES
 (0, 'BIENVENIDA', 'Bienvenida y charla de seguridad', 0, 20, 'Muelle comunitario',
  'Muelle y canoas artesanales', 'Quiénes somos y cómo cuidamos el humedal', 'Charla participativa',
  'Mapa ilustrado del humedal', 'RNT-PRUEBA-001'),
 (1, 'INTERMEDIA', 'Navegación de avistamiento', 20, 140, 'Espejo de agua',
  'Aves acuáticas y vegetación de ribera', 'El humedal como hogar de aves residentes y migratorias',
  'Observación guiada y silencio activo', 'Guía de aves plastificada y binoculares', 'RNT-PRUEBA-001'),
 (2, 'CIERRE', 'Desayuno y cierre', 140, 180, 'Kiosco de Sabores del Humedal',
  'Gastronomía tradicional', 'Lo que el humedal nos da y lo que le devolvemos', 'Diálogo de saberes',
  'Mesa de productos locales', 'RNT-PRUEBA-002')
) AS v(orden, tipo, nombre, inicio, fin, sector, recurso, tema, tecnica, apoyo, responsable)
JOIN recorrido r ON r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
JOIN cat_tipo_estacion te ON te.codigo = v.tipo
JOIN prestador_turistico pt ON pt.numero_registro = v.responsable;

INSERT INTO tarifa (id_recorrido, id_tipo_tarifa, visitantes_desde, visitantes_hasta, valor_cop)
SELECT r.id_recorrido, tt.id_tipo_tarifa, v.desde, v.hasta, v.valor
FROM (VALUES
 ('PUBLICO_POR_PERSONA', 1, 3, 95000),
 ('PUBLICO_POR_PERSONA', 4, 8, 80000),
 ('PUBLICO_POR_PERSONA', 9, NULL, 70000),
 ('GRUPO_ESPECIAL', 10, 30, 65000),
 ('NETA_OPERADOR', 1, NULL, 60000)
) AS v(tipo, desde, hasta, valor)
JOIN recorrido r ON r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
JOIN cat_tipo_tarifa tt ON tt.codigo = v.tipo;

INSERT INTO tarifa (id_recorrido, id_tipo_tarifa, visitantes_desde, visitantes_hasta, valor_cop)
SELECT r.id_recorrido, tt.id_tipo_tarifa, 1, NULL, 35000
FROM recorrido r, cat_tipo_tarifa tt
WHERE r.nombre_comercial = 'Sendero de los Guaduales (prueba)' AND tt.codigo = 'PUBLICO_POR_PERSONA';

INSERT INTO recorrido_eje_tematico (id_recorrido, id_eje_tematico, detalle)
SELECT r.id_recorrido, c.id_eje_tematico, NULL
FROM recorrido r JOIN cat_eje_tematico c ON c.codigo IN ('AVITURISMO', 'RECORRIDO_ACUATICO')
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO recorrido_tipo_acceso_vial (id_recorrido, id_tipo_acceso_vial)
SELECT r.id_recorrido, c.id_tipo_acceso_vial
FROM recorrido r JOIN cat_tipo_acceso_vial c ON c.codigo IN ('PAVIMENTADO', 'FLUVIAL')
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO recorrido_temporada (id_recorrido, id_temporada)
SELECT r.id_recorrido, c.id_temporada
FROM recorrido r JOIN cat_temporada c ON c.codigo = 'TODO_ANIO'
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO recorrido_publico_objetivo (id_recorrido, id_publico_objetivo)
SELECT r.id_recorrido, c.id_publico_objetivo
FROM recorrido r JOIN cat_publico_objetivo c ON c.codigo IN ('FAMILIAS', 'OBSERVADORES_AVES')
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO recorrido_servicio_incluido (id_recorrido, id_servicio_incluido, detalle)
SELECT r.id_recorrido, c.id_servicio_incluido, NULL
FROM recorrido r JOIN cat_servicio_incluido c
  ON c.codigo IN ('GUIANZA', 'ALIMENTACION', 'HIDRATACION', 'SEGURO_ASISTENCIA', 'EQUIPO_ESPECIALIZADO', 'APORTE_AMBIENTAL')
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO recorrido_perfil_talento (id_recorrido, id_perfil_talento_humano, cantidad_personas)
SELECT r.id_recorrido, c.id_perfil_talento_humano, v.cantidad
FROM (VALUES ('GUIA_PROFESIONAL', 1), ('INTERPRETE_AMBIENTAL', 1), ('ANFITRION_ARTESANO', 2)) AS v(perfil, cantidad)
JOIN recorrido r ON r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
JOIN cat_perfil_talento_humano c ON c.codigo = v.perfil;

INSERT INTO recorrido_equipamiento (id_recorrido, id_equipamiento, detalle)
SELECT r.id_recorrido, c.id_equipamiento, v.detalle
FROM (VALUES
 ('CHALECO_SALVAVIDAS', 'Uno por visitante y por guía'),
 ('BINOCULARES', '8 pares'),
 ('BOTIQUIN', 'Botiquín tipo B en cada canoa')
) AS v(equipo, detalle)
JOIN recorrido r ON r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
JOIN cat_equipamiento c ON c.codigo = v.equipo;

INSERT INTO recorrido_riesgo (id_recorrido, id_riesgo, id_nivel_riesgo, medidas_preventivas, protocolo_reaccion)
SELECT r.id_recorrido, cr.id_riesgo, nr.id_nivel_riesgo, cr.medida_preventiva_sugerida, cr.protocolo_reaccion_sugerido
FROM (VALUES
 ('CRECIENTE_TORMENTA', 'ALTO'), ('CAIDAS_INMERSION', 'MEDIO'),
 ('PICADURAS_ALERGIAS', 'MEDIO'), ('EXTRAVIO_FALLA_EMBARCACION', 'BAJO')
) AS v(riesgo, nivel)
JOIN recorrido r ON r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
JOIN cat_riesgo cr ON cr.codigo = v.riesgo
JOIN cat_nivel_riesgo nr ON nr.codigo = v.nivel;

INSERT INTO recorrido_requisito_legal (id_recorrido, id_requisito_legal, esta_cumplido)
SELECT r.id_recorrido, c.id_requisito_legal, v.cumplido
FROM (VALUES ('POLIZA_ACCIDENTES', true), ('RNT_ACTIVO', true),
             ('CONSENTIMIENTO_INFORMADO', true), ('PLAN_CONTINGENCIA', false)) AS v(requisito, cumplido)
JOIN recorrido r ON r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
JOIN cat_requisito_legal c ON c.codigo = v.requisito;

INSERT INTO recorrido_sostenibilidad (id_recorrido, id_criterio_sostenibilidad, esta_cumplido, detalle)
SELECT r.id_recorrido, c.id_criterio_sostenibilidad, true,
       CASE c.codigo WHEN 'APORTE_CONSERVACION' THEN '5 % de cada tarifa para la siembra de especies nativas' END
FROM recorrido r CROSS JOIN cat_criterio_sostenibilidad c
WHERE r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)';

INSERT INTO entidad_emergencia (id_tipo_entidad_emergencia, id_municipio, nombre, telefono)
SELECT t.id_tipo_entidad_emergencia, m.id_municipio, v.nombre, v.telefono
FROM (VALUES
 ('SALUD', 'Centro de salud de Guacarí (prueba)', '123'),
 ('BOMBEROS_DEFENSA_CIVIL', 'Bomberos voluntarios de Guacarí (prueba)', '119'),
 ('POLICIA', 'Policía de Turismo (prueba)', '123')
) AS v(tipo, nombre, telefono)
JOIN cat_tipo_entidad_emergencia t ON t.codigo = v.tipo
CROSS JOIN municipio m
WHERE m.codigo_dane = '76318';

INSERT INTO recorrido_entidad_emergencia (id_recorrido, id_entidad_emergencia, tiempo_traslado_minutos)
SELECT r.id_recorrido, e.id_entidad_emergencia, v.minutos
FROM (VALUES
 ('Centro de salud de Guacarí (prueba)', 15),
 ('Bomberos voluntarios de Guacarí (prueba)', 20),
 ('Policía de Turismo (prueba)', 10)
) AS v(entidad, minutos)
JOIN recorrido r ON r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
JOIN entidad_emergencia e ON e.nombre = v.entidad;

INSERT INTO recorrido_alistamiento (id_recorrido, id_item_alistamiento, esta_cumplido, fecha_cumplimiento)
SELECT r.id_recorrido, c.id_item_alistamiento, v.cumplido, v.fecha
FROM (VALUES
 ('FICHA_TECNICA', true, current_date),
 ('GUION_INTERPRETATIVO', true, current_date),
 ('PROTOCOLO_RIESGO', true, current_date),
 ('MATRIZ_COSTOS', true, current_date),
 ('PIEZAS_GRAFICAS', false, NULL::date)
) AS v(item, cumplido, fecha)
JOIN recorrido r ON r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
JOIN cat_item_alistamiento c ON c.codigo = v.item;

-- Formulario de portafolio del PST (validado y firmado) y ficha técnica del recorrido (diligenciada)
INSERT INTO diligenciamiento (id_instrumento, id_prestador_turistico, id_recorrido, id_estado_diligenciamiento,
       id_persona_elabora, id_persona_valida, fecha_validacion, acepta_declaracion_veracidad,
       id_persona_firmante, fecha_declaracion)
SELECT i.id_instrumento, pt.id_prestador_turistico, NULL, ed.id_estado_diligenciamiento,
       elabora.id_persona, valida.id_persona, current_date, true, elabora.id_persona, current_date
FROM instrumento i, prestador_turistico pt, cat_estado_diligenciamiento ed, persona elabora, persona valida
WHERE i.codigo = 'FRM-POR-MV-02' AND i.version = '1.0'
  AND pt.numero_registro = 'RNT-PRUEBA-001' AND ed.codigo = 'VALIDADO'
  AND elabora.numero_documento = '1000000001' AND valida.numero_documento = '1000000003';

INSERT INTO diligenciamiento (id_instrumento, id_prestador_turistico, id_recorrido, id_estado_diligenciamiento,
       id_persona_elabora)
SELECT i.id_instrumento, r.id_prestador_lider, r.id_recorrido, ed.id_estado_diligenciamiento, p.id_persona
FROM instrumento i, recorrido r, cat_estado_diligenciamiento ed, persona p
WHERE i.codigo = 'FT-TN-MV-01' AND i.version = '1.0'
  AND r.nombre_comercial = 'Amanecer en la Madrevieja (prueba)'
  AND ed.codigo = 'DILIGENCIADO' AND p.numero_documento = '1000000001';

/* =====================================================================
   14. RECARGA DE LA API Y RESUMEN DE VERIFICACIÓN
   Para probar la seguridad: en el SQL Editor elija el rol "anon" (selector
   de rol) y ejecute  SELECT * FROM turismo.vw_portafolio_recorrido;
   debe ver solo el recorrido PUBLICADO. Con "postgres" ve los dos.
   ===================================================================== */
NOTIFY pgrst, 'reload schema';

-- Función temporal (solo dura esta sesión) para contar filas reales de cada tabla.
CREATE FUNCTION pg_temp.fn_contar_filas(p_tabla text) RETURNS bigint AS $$
DECLARE n bigint;
BEGIN
    EXECUTE format('SELECT count(*) FROM turismo.%I', p_tabla) INTO n;
    RETURN n;
END;
$$ LANGUAGE plpgsql;

SELECT 'Tablas' AS elemento, count(*)::int AS total FROM pg_tables WHERE schemaname = 'turismo'
UNION ALL
SELECT 'Tablas con RLS activo', count(*)::int FROM pg_tables WHERE schemaname = 'turismo' AND rowsecurity
UNION ALL
SELECT 'Vistas', count(*)::int FROM pg_views WHERE schemaname = 'turismo'
UNION ALL
SELECT 'Políticas RLS', count(*)::int FROM pg_policies WHERE schemaname = 'turismo'
UNION ALL
SELECT 'Triggers', count(*)::int
  FROM pg_trigger tg JOIN pg_class c ON c.oid = tg.tgrelid
 WHERE c.relnamespace = 'turismo'::regnamespace AND NOT tg.tgisinternal
UNION ALL
SELECT 'Tablas con datos', count(*)::int
  FROM pg_tables t
 WHERE t.schemaname = 'turismo'
   AND pg_temp.fn_contar_filas(t.tablename) > 0
UNION ALL
SELECT 'Recorridos en vw_portafolio_recorrido', count(*)::int FROM vw_portafolio_recorrido;
