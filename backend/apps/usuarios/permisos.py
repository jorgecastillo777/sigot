"""
Catálogo de permisos de SIGOT.

Los permisos de cada rol se guardan en la base de datos (Rol.permisos) y el administrador
puede modificarlos desde el panel, sin depender de un desarrollador.
El rol Administrador siempre conserva todos los permisos.
"""

PERMISOS = {
    "usuarios.gestionar": "Administrar usuarios, roles y operadores turísticos",
    "destinos.gestionar": "Gestionar destinos turísticos y categorías",
    "servicios.gestionar": "Gestionar hoteles, tarifas y actividades",
    "paquetes.gestionar": "Crear y administrar paquetes turísticos y su disponibilidad",
    "ofertas.gestionar": "Crear y administrar ofertas y promociones",
    "itinerarios.gestionar": "Crear y modificar itinerarios",
    "reservas.crear": "Solicitar reservas y pagarlas en línea",
    "reservas.gestionar": "Consultar y gestionar reservas",
    "cotizaciones.gestionar": "Generar y enviar cotizaciones",
    "seguros.gestionar": "Registrar y configurar seguros de viajero",
    "capacitaciones.gestionar": "Administrar capacitaciones, participantes y asistencia",
    "capacitaciones.inscribirse": "Inscribirse en capacitaciones",
    "reportes.ver": "Consultar reportes y estadísticas",
    "chatbot.gestionar": "Administrar las preguntas frecuentes del chatbot",
    "turismo.gestionar": "Gestionar prestadores y recorridos de turismo de naturaleza (Madrevieja Videles)",
    "turismo.catalogos": "Administrar los catálogos y la división territorial del módulo de turismo",
}

PERMISOS_POR_DEFECTO = {
    "ADMIN": list(PERMISOS),
    "OPERADOR": [
        "servicios.gestionar",
        "paquetes.gestionar",
        "ofertas.gestionar",
        "itinerarios.gestionar",
        "reservas.gestionar",
        "cotizaciones.gestionar",
        "capacitaciones.inscribirse",
        "reportes.ver",
        "turismo.gestionar",
    ],
    "CLIENTE": ["reservas.crear", "capacitaciones.inscribirse"],
}
