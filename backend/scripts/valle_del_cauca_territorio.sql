/* =====================================================================
   SIGOT - Territorio del Valle del Cauca (enfoque regional)
   Los 42 municipios del departamento con su código DANE.
   Es idempotente: se puede ejecutar varias veces (no duplica ni borra nada).
   - Local / Render: lo aplica solo "python manage.py cargar_esquema".
   - Supabase: también puede pegarse en el SQL Editor después del script principal.
   Agregue corregimientos y veredas del territorio desde el panel
   (Turismo de naturaleza > Territorio) o con INSERT como los de abajo.
   ===================================================================== */
SET search_path TO turismo;

INSERT INTO departamento (codigo_dane, nombre) VALUES ('76', 'Valle del Cauca')
ON CONFLICT (codigo_dane) DO NOTHING;

INSERT INTO municipio (id_departamento, codigo_dane, nombre)
SELECT d.id_departamento, v.codigo, v.nombre
FROM departamento d
CROSS JOIN (VALUES
 ('76001','Santiago de Cali'), ('76020','Alcalá'), ('76036','Andalucía'), ('76041','Ansermanuevo'),
 ('76054','Argelia'), ('76100','Bolívar'), ('76109','Buenaventura'), ('76111','Guadalajara de Buga'),
 ('76113','Bugalagrande'), ('76122','Caicedonia'), ('76126','Calima (El Darién)'), ('76130','Candelaria'),
 ('76147','Cartago'), ('76233','Dagua'), ('76243','El Águila'), ('76246','El Cairo'),
 ('76248','El Cerrito'), ('76250','El Dovio'), ('76275','Florida'), ('76306','Ginebra'),
 ('76318','Guacarí'), ('76364','Jamundí'), ('76377','La Cumbre'), ('76400','La Unión'),
 ('76403','La Victoria'), ('76497','Obando'), ('76520','Palmira'), ('76563','Pradera'),
 ('76606','Restrepo'), ('76616','Riofrío'), ('76622','Roldanillo'), ('76670','San Pedro'),
 ('76736','Sevilla'), ('76823','Toro'), ('76828','Trujillo'), ('76834','Tuluá'),
 ('76845','Ulloa'), ('76863','Versalles'), ('76869','Vijes'), ('76890','Yotoco'),
 ('76892','Yumbo'), ('76895','Zarzal')
) AS v(codigo, nombre)
WHERE d.codigo_dane = '76'
ON CONFLICT (codigo_dane) DO NOTHING;

SET search_path TO public;
