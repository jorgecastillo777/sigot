# Modelo de datos de SIGOT (esquema `public`)

Diagrama entidad-relación de las 28 tablas de SIGOT, generado a partir de los modelos de Django (`backend/apps/*/models.py`). GitHub y VS Code (con la extensión *Markdown Preview Mermaid Support*) lo muestran como imagen.

El modelo del módulo de turismo de naturaleza (esquema `turismo`, 58 tablas) está en [`diagrama_er_turismo.png`](diagrama_er_turismo.png).

Convenciones: **PK** llave primaria · **FK** llave foránea · **UK** valor único. `}o--||` = muchos a uno obligatorio; `}o--o|` = muchos a uno opcional; `||--||` = uno a uno; `}o--o{` = muchos a muchos.

```mermaid
erDiagram
    USUARIOS_ROL {
        bigint id PK
        varchar codigo UK
        varchar nombre
        text descripcion
        json permisos
    }
    USUARIOS_USUARIO {
        bigint id PK
        varchar password
        timestamp last_login
        boolean is_superuser
        boolean is_staff
        boolean is_active
        timestamp date_joined
        varchar email UK
        varchar first_name
        varchar last_name
        varchar tipo_documento
        varchar numero_documento
        varchar telefono
        varchar foto
        int rol_id FK
        boolean acepta_tratamiento_datos
        timestamp fecha_aceptacion_datos
    }
    USUARIOS_OPERADORTURISTICO {
        bigint id PK
        timestamp creado
        timestamp actualizado
        int usuario_id FK
        varchar razon_social
        varchar nit UK
        varchar rnt
        text descripcion
        varchar telefono
        varchar whatsapp
        varchar email_contacto
        varchar direccion
        varchar ciudad
        varchar sitio_web
        varchar logo
        boolean aprobado
        timestamp fecha_aprobacion
    }
    DESTINOS_CATEGORIA {
        bigint id PK
        varchar nombre UK
        text descripcion
        varchar icono
        boolean activa
    }
    DESTINOS_DESTINO {
        bigint id PK
        timestamp creado
        timestamp actualizado
        varchar nombre
        varchar slug UK
        int categoria_id FK
        varchar descripcion_corta
        text descripcion
        varchar ciudad
        varchar departamento
        varchar pais
        decimal latitud
        decimal longitud
        varchar clima
        varchar mejor_epoca
        boolean destacado
        boolean activo
    }
    DESTINOS_IMAGENDESTINO {
        bigint id PK
        varchar imagen
        varchar url_externa
        varchar descripcion
        boolean es_principal
        smallint orden
        int destino_id FK
    }
    SERVICIOS_HOTEL {
        bigint id PK
        timestamp creado
        timestamp actualizado
        varchar nombre
        int destino_id FK
        int operador_id FK
        text descripcion
        smallint estrellas
        varchar direccion
        varchar telefono
        varchar email
        varchar comodidades
        varchar imagen
        varchar imagen_externa
        boolean activo
    }
    SERVICIOS_TARIFAHOTEL {
        bigint id PK
        int hotel_id FK
        varchar tipo_habitacion
        varchar temporada
        smallint capacidad
        decimal precio_noche
        int habitaciones_disponibles
        boolean disponible
    }
    SERVICIOS_ACTIVIDAD {
        bigint id PK
        timestamp creado
        timestamp actualizado
        varchar nombre
        int destino_id FK
        int operador_id FK
        varchar tipo
        text descripcion
        decimal precio
        int duracion_minutos
        time hora_inicio
        varchar horario
        int cupo_maximo
        text incluye
        varchar imagen
        varchar imagen_externa
        boolean activo
    }
    PAQUETES_PAQUETE {
        bigint id PK
        timestamp creado
        timestamp actualizado
        int operador_id FK
        varchar nombre
        varchar slug UK
        varchar descripcion_corta
        text descripcion
        decimal precio_persona
        smallint duracion_dias
        smallint noches
        smallint personas_minimas
        text incluye
        text no_incluye
        text recomendaciones
        varchar estado
        boolean destacado
    }
    PAQUETES_PAQUETEHOTEL {
        bigint id PK
        int paquete_id FK
        int hotel_id FK
        smallint noches
        varchar tipo_habitacion
        smallint orden
    }
    PAQUETES_IMAGENPAQUETE {
        bigint id PK
        varchar imagen
        varchar url_externa
        varchar descripcion
        boolean es_principal
        smallint orden
        int paquete_id FK
    }
    PAQUETES_SALIDAPAQUETE {
        bigint id PK
        timestamp creado
        timestamp actualizado
        int paquete_id FK
        date fecha_salida
        int cupos_totales
        int cupos_disponibles
        boolean activa
    }
    OFERTAS_OFERTA {
        bigint id PK
        timestamp creado
        timestamp actualizado
        int operador_id FK
        varchar titulo
        text descripcion
        varchar tipo_descuento
        decimal valor
        date fecha_inicio
        date fecha_fin
        boolean destacada
        boolean activa
        varchar imagen
        varchar imagen_externa
    }
    ITINERARIOS_ITINERARIO {
        bigint id PK
        timestamp creado
        timestamp actualizado
        int paquete_id FK
        text descripcion_general
    }
    ITINERARIOS_ITINERARIODIA {
        bigint id PK
        int itinerario_id FK
        smallint numero_dia
        varchar titulo
        text descripcion
        int hotel_id FK
    }
    ITINERARIOS_ITINERARIOITEM {
        bigint id PK
        int dia_id FK
        time hora_inicio
        int duracion_minutos
        varchar titulo
        text descripcion
        int actividad_id FK
        int destino_id FK
        varchar lugar
    }
    SEGUROS_SEGURO {
        bigint id PK
        timestamp creado
        timestamp actualizado
        varchar nombre
        varchar aseguradora
        text descripcion
        text cobertura
        varchar tipo_cobro
        decimal costo
        decimal valor_asegurado
        boolean activo
    }
    RESERVAS_RESERVA {
        bigint id PK
        timestamp creado
        timestamp actualizado
        varchar codigo UK
        int cliente_id FK
        int salida_id FK
        varchar tipo
        varchar nombre_grupo
        smallint num_personas
        decimal precio_persona
        decimal subtotal
        decimal descuento
        decimal total_seguros
        decimal total
        int oferta_id FK
        varchar estado
        text observaciones
        int creada_por_id FK
    }
    RESERVAS_VIAJERO {
        bigint id PK
        int reserva_id FK
        varchar nombres
        varchar apellidos
        varchar tipo_documento
        varchar numero_documento
        date fecha_nacimiento
        varchar telefono
        varchar email
        boolean es_titular
    }
    RESERVAS_SEGUROVIAJERO {
        bigint id PK
        int viajero_id FK
        int seguro_id FK
        decimal costo_aplicado
    }
    RESERVAS_HISTORIALESTADORESERVA {
        bigint id PK
        int reserva_id FK
        varchar estado_anterior
        varchar estado_nuevo
        int usuario_id FK
        varchar comentario
        timestamp fecha
    }
    RESERVAS_COTIZACION {
        bigint id PK
        timestamp creado
        timestamp actualizado
        varchar codigo UK
        int operador_id FK
        int paquete_id FK
        int salida_id FK
        varchar nombre_cliente
        varchar email_cliente
        varchar telefono_cliente
        smallint num_personas
        int seguro_id FK
        decimal precio_persona
        decimal subtotal
        decimal descuento
        decimal total_seguros
        decimal total
        date vigencia_hasta
        varchar estado
        text observaciones
        int reserva_id FK
        int creada_por_id FK
    }
    PAGOS_PAGO {
        bigint id PK
        timestamp creado
        timestamp actualizado
        int reserva_id FK
        varchar referencia UK
        varchar monto_centavos
        varchar moneda
        varchar proveedor
        varchar estado
        varchar transaccion_id
        varchar metodo_pago
        json respuesta
    }
    CAPACITACIONES_CAPACITACION {
        bigint id PK
        timestamp creado
        timestamp actualizado
        varchar titulo
        text descripcion
        varchar instructor
        varchar modalidad
        varchar lugar
        varchar enlace
        date fecha
        time hora_inicio
        time hora_fin
        int cupo
        varchar dirigida_a
        varchar estado
        int creada_por_id FK
    }
    CAPACITACIONES_PARTICIPANTE {
        bigint id PK
        int capacitacion_id FK
        int usuario_id FK
        timestamp fecha_inscripcion
        boolean asistio
        varchar observaciones
    }
    CHATBOT_PREGUNTAFRECUENTE {
        bigint id PK
        timestamp creado
        timestamp actualizado
        varchar pregunta
        text respuesta
        varchar palabras_clave
        varchar categoria
        boolean activa
        smallint orden
    }
    CHATBOT_CONVERSACIONCHATBOT {
        bigint id PK
        varchar sesion
        int usuario_id FK
        varchar mensaje
        varchar intencion
        text respuesta
        timestamp fecha
    }
    USUARIOS_ROL }o--o| USUARIOS_USUARIO : "rol"
    USUARIOS_USUARIO ||--|| USUARIOS_OPERADORTURISTICO : "usuario"
    DESTINOS_CATEGORIA }o--|| DESTINOS_DESTINO : "categoria"
    DESTINOS_DESTINO }o--|| DESTINOS_IMAGENDESTINO : "destino"
    DESTINOS_DESTINO }o--|| SERVICIOS_HOTEL : "destino"
    USUARIOS_OPERADORTURISTICO }o--o| SERVICIOS_HOTEL : "operador"
    SERVICIOS_HOTEL }o--|| SERVICIOS_TARIFAHOTEL : "hotel"
    DESTINOS_DESTINO }o--|| SERVICIOS_ACTIVIDAD : "destino"
    USUARIOS_OPERADORTURISTICO }o--o| SERVICIOS_ACTIVIDAD : "operador"
    USUARIOS_OPERADORTURISTICO }o--|| PAQUETES_PAQUETE : "operador"
    PAQUETES_PAQUETE }o--o{ DESTINOS_DESTINO : "destinos"
    PAQUETES_PAQUETE }o--o{ SERVICIOS_ACTIVIDAD : "actividades"
    PAQUETES_PAQUETE }o--o{ SERVICIOS_HOTEL : "hoteles"
    PAQUETES_PAQUETE }o--o{ SEGUROS_SEGURO : "seguros"
    PAQUETES_PAQUETE }o--|| PAQUETES_PAQUETEHOTEL : "paquete"
    SERVICIOS_HOTEL }o--|| PAQUETES_PAQUETEHOTEL : "hotel"
    PAQUETES_PAQUETE }o--|| PAQUETES_IMAGENPAQUETE : "paquete"
    PAQUETES_PAQUETE }o--|| PAQUETES_SALIDAPAQUETE : "paquete"
    USUARIOS_OPERADORTURISTICO }o--o| OFERTAS_OFERTA : "operador"
    OFERTAS_OFERTA }o--o{ PAQUETES_PAQUETE : "paquetes"
    PAQUETES_PAQUETE ||--|| ITINERARIOS_ITINERARIO : "paquete"
    ITINERARIOS_ITINERARIO }o--|| ITINERARIOS_ITINERARIODIA : "itinerario"
    SERVICIOS_HOTEL }o--o| ITINERARIOS_ITINERARIODIA : "hotel"
    ITINERARIOS_ITINERARIODIA }o--|| ITINERARIOS_ITINERARIOITEM : "dia"
    SERVICIOS_ACTIVIDAD }o--o| ITINERARIOS_ITINERARIOITEM : "actividad"
    DESTINOS_DESTINO }o--o| ITINERARIOS_ITINERARIOITEM : "destino"
    USUARIOS_USUARIO }o--|| RESERVAS_RESERVA : "cliente"
    PAQUETES_SALIDAPAQUETE }o--|| RESERVAS_RESERVA : "salida"
    OFERTAS_OFERTA }o--o| RESERVAS_RESERVA : "oferta"
    USUARIOS_USUARIO }o--o| RESERVAS_RESERVA : "creada_por"
    RESERVAS_RESERVA }o--|| RESERVAS_VIAJERO : "reserva"
    RESERVAS_VIAJERO }o--o{ SEGUROS_SEGURO : "seguros"
    RESERVAS_VIAJERO }o--|| RESERVAS_SEGUROVIAJERO : "viajero"
    SEGUROS_SEGURO }o--|| RESERVAS_SEGUROVIAJERO : "seguro"
    RESERVAS_RESERVA }o--|| RESERVAS_HISTORIALESTADORESERVA : "reserva"
    USUARIOS_USUARIO }o--o| RESERVAS_HISTORIALESTADORESERVA : "usuario"
    USUARIOS_OPERADORTURISTICO }o--|| RESERVAS_COTIZACION : "operador"
    PAQUETES_PAQUETE }o--|| RESERVAS_COTIZACION : "paquete"
    PAQUETES_SALIDAPAQUETE }o--o| RESERVAS_COTIZACION : "salida"
    SEGUROS_SEGURO }o--o| RESERVAS_COTIZACION : "seguro"
    RESERVAS_RESERVA ||--|| RESERVAS_COTIZACION : "reserva"
    USUARIOS_USUARIO }o--o| RESERVAS_COTIZACION : "creada_por"
    RESERVAS_RESERVA }o--|| PAGOS_PAGO : "reserva"
    USUARIOS_USUARIO }o--o| CAPACITACIONES_CAPACITACION : "creada_por"
    CAPACITACIONES_CAPACITACION }o--|| CAPACITACIONES_PARTICIPANTE : "capacitacion"
    USUARIOS_USUARIO }o--|| CAPACITACIONES_PARTICIPANTE : "usuario"
    USUARIOS_USUARIO }o--o| CHATBOT_CONVERSACIONCHATBOT : "usuario"
```
