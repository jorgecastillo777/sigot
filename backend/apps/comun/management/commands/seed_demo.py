"""
Carga datos de demostración realistas (turismo en Colombia) para probar SIGOT.

    python manage.py seed_demo            # carga los datos
    python manage.py seed_demo --si-vacia # solo si la base de datos no tiene destinos (se usa en Render)

La contraseña de todos los usuarios demo se toma de la variable DEMO_PASSWORD.
"""

import random
import secrets
from datetime import time, timedelta
from decimal import Decimal

from decouple import config
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.capacitaciones.models import Capacitacion, Participante
from apps.chatbot.models import PreguntaFrecuente
from apps.comun.utils import generar_codigo
from apps.destinos.models import Categoria, Destino, ImagenDestino
from apps.itinerarios.models import Itinerario, ItinerarioDia, ItinerarioItem
from apps.ofertas.models import Oferta
from apps.pagos.models import Pago
from apps.paquetes.models import ImagenPaquete, Paquete, PaqueteHotel, SalidaPaquete
from apps.reservas.models import Cotizacion, HistorialEstadoReserva, Reserva, SeguroViajero, Viajero
from apps.reservas.services import calcular_valores
from apps.seguros.models import Seguro
from apps.servicios.models import Actividad, Hotel, TarifaHotel
from apps.usuarios.models import OperadorTuristico, Rol, Usuario


def foto(semilla, ancho=1200, alto=800):
    """Imagen de muestra estable para la demostración (puede reemplazarse subiendo fotos reales)."""
    return f"https://picsum.photos/seed/sigot-{semilla}/{ancho}/{alto}"


CATEGORIAS = [
    ("Playa y mar", "palmtree", "Destinos de sol, playa y deportes náuticos."),
    ("Montaña y naturaleza", "mountain", "Paisajes andinos, senderismo y aire puro."),
    ("Cultural e histórico", "landmark", "Ciudades coloniales, museos y tradición."),
    ("Aventura", "compass", "Deportes extremos y experiencias llenas de adrenalina."),
    ("Ecoturismo", "leaf", "Selva, ríos y biodiversidad única."),
    ("Café y gastronomía", "coffee", "Rutas del café, sabores y cocina regional."),
]

DESTINOS = [
    # nombre, categoría, ciudad, departamento, lat, lng, clima, época, destacado, descripción corta
    (
        "Santiago de Cali",
        "Cultural e histórico",
        "Cali",
        "Valle del Cauca",
        "3.451647",
        "-76.532013",
        "Cálido, 25 °C",
        "Todo el año (Feria de Cali en diciembre)",
        True,
        "Capital mundial de la salsa, cocina del Pacífico y el cerro de las Tres Cruces.",
    ),
    (
        "Juanchaco y Ladrilleros",
        "Playa y mar",
        "Buenaventura",
        "Valle del Cauca",
        "3.932500",
        "-77.362800",
        "Cálido húmedo, 27 °C",
        "Julio a octubre (ballenas jorobadas)",
        True,
        "Playas del Pacífico, selva húmeda y avistamiento de ballenas jorobadas.",
    ),
    (
        "San Cipriano",
        "Ecoturismo",
        "Buenaventura (San Cipriano)",
        "Valle del Cauca",
        "3.837200",
        "-76.892500",
        "Cálido húmedo, 26 °C",
        "Todo el año",
        True,
        "Reserva de selva y ríos cristalinos a la que se llega en brujita sobre la vía férrea.",
    ),
    (
        "Ginebra",
        "Café y gastronomía",
        "Ginebra",
        "Valle del Cauca",
        "3.724200",
        "-76.267500",
        "Templado, 23 °C",
        "Junio (Festival Mono Núñez) y todo el año",
        True,
        "Sancocho de gallina, fincas cafeteras, música andina y el río Guabas.",
    ),
    (
        "Guadalajara de Buga",
        "Cultural e histórico",
        "Buga",
        "Valle del Cauca",
        "3.900900",
        "-76.297800",
        "Cálido, 24 °C",
        "Todo el año",
        False,
        "Basílica del Señor de los Milagros, centro histórico y manjar blanco.",
    ),
    (
        "Lago Calima",
        "Montaña y naturaleza",
        "Calima El Darién",
        "Valle del Cauca",
        "3.933300",
        "-76.483300",
        "Templado ventoso, 20 °C",
        "Todo el año (vientos de julio a septiembre)",
        False,
        "Lago de montaña famoso por el kitesurf, el windsurf y la cultura Calima.",
    ),
    (
        "El Cerrito y Hacienda El Paraíso",
        "Cultural e histórico",
        "El Cerrito",
        "Valle del Cauca",
        "3.687500",
        "-76.313000",
        "Cálido, 24 °C",
        "Todo el año",
        False,
        "Escenario de la novela María de Jorge Isaacs y ruta de las haciendas azucareras.",
    ),
    (
        "Roldanillo",
        "Aventura",
        "Roldanillo",
        "Valle del Cauca",
        "4.413000",
        "-76.155000",
        "Cálido, 25 °C",
        "Diciembre a marzo y julio a septiembre",
        False,
        "Capital del parapente en Colombia y sede del Museo Rayo de arte latinoamericano.",
    ),
    (
        "Farallones de Cali",
        "Ecoturismo",
        "Pance",
        "Valle del Cauca",
        "3.383300",
        "-76.633300",
        "Templado a frío, 15 °C",
        "Diciembre a marzo",
        True,
        "Bosque de niebla, cascadas y ríos cristalinos en el Parque Nacional Natural Farallones.",
    ),
    (
        "Madrevieja Videles",
        "Ecoturismo",
        "Guacarí",
        "Valle del Cauca",
        "3.763000",
        "-76.333000",
        "Cálido, 24 °C",
        "Temporada seca (diciembre a marzo y julio a agosto)",
        False,
        "Humedal del río Cauca con aves residentes y migratorias, navegación artesanal y saberes locales.",
    ),
]

HOTELES = {
    "Santiago de Cali": ("Hotel Salsa y Ermita", 4, "wifi, piscina, desayuno, aire acondicionado"),
    "Juanchaco y Ladrilleros": ("Posada Ballena Azul", 3, "wifi, vista al mar, desayuno"),
    "San Cipriano": ("Cabañas Río Escalerete", 2, "ventilador, desayuno, guía local"),
    "Ginebra": ("Finca Hotel Río Guabas", 3, "wifi, piscina, desayuno típico"),
    "Guadalajara de Buga": ("Hotel Colonial de Buga", 4, "wifi, gimnasio, desayuno"),
    "Lago Calima": ("Eco Hotel Vientos del Calima", 3, "wifi, vista al lago, desayuno"),
    "El Cerrito y Hacienda El Paraíso": ("Hacienda Hotel Cañaduzales", 3, "wifi, piscina, desayuno"),
    "Roldanillo": ("Hostal Alas de Roldanillo", 3, "wifi, desayuno, terraza"),
    "Farallones de Cali": ("Eco Lodge Pance", 3, "desayuno, senderos, chimenea"),
    "Madrevieja Videles": ("Finca Agroturística Los Samanes", 3, "desayuno, huerta, observación de aves"),
}

ACTIVIDADES = [
    # nombre, destino, tipo, precio, minutos, hora
    ("Tour de salsa y cultura caleña", "Santiago de Cali", "CULTURAL", 90000, 180, time(19, 0)),
    ("Ascenso al cerro de las Tres Cruces", "Santiago de Cali", "NATURALEZA", 60000, 240, time(6, 0)),
    ("Avistamiento de ballenas jorobadas", "Juanchaco y Ladrilleros", "NAUTICA", 180000, 240, time(8, 0)),
    ("Tarde en playa Ladrilleros", "Juanchaco y Ladrilleros", "RELAX", 50000, 180, time(14, 0)),
    ("Viaje en brujita por la selva", "San Cipriano", "AVENTURA", 70000, 120, time(9, 0)),
    ("Baño en las piscinas naturales del río", "San Cipriano", "RELAX", 40000, 180, time(11, 0)),
    ("Caminata por el río Guabas", "Ginebra", "NATURALEZA", 55000, 180, time(8, 0)),
    ("Tour de café y sancocho en Ginebra", "Ginebra", "GASTRONOMIA", 95000, 180, time(12, 0)),
    ("Recorrido por la Basílica y el centro histórico", "Guadalajara de Buga", "CULTURAL", 45000, 150, time(9, 0)),
    ("Ruta del manjar blanco bugueño", "Guadalajara de Buga", "GASTRONOMIA", 50000, 120, time(14, 0)),
    ("Clase de kitesurf en el Lago Calima", "Lago Calima", "AVENTURA", 220000, 180, time(10, 0)),
    ("Paseo en lancha por el Lago Calima", "Lago Calima", "NAUTICA", 60000, 90, time(15, 0)),
    ("Visita a la Hacienda El Paraíso", "El Cerrito y Hacienda El Paraíso", "CULTURAL", 40000, 150, time(9, 30)),
    ("Vuelo en parapente sobre Roldanillo", "Roldanillo", "AVENTURA", 200000, 60, time(10, 0)),
    ("Visita al Museo Rayo", "Roldanillo", "CULTURAL", 30000, 90, time(15, 0)),
    ("Ruta a las cascadas de Pance", "Farallones de Cali", "NATURALEZA", 80000, 300, time(7, 30)),
    ("Avistamiento de aves en el humedal", "Madrevieja Videles", "NATURALEZA", 70000, 210, time(6, 0)),
    ("Almuerzo típico en finca de Guacarí", "Madrevieja Videles", "GASTRONOMIA", 45000, 90, time(12, 0)),
]

PAQUETES = [
    # nombre, operador, destinos, precio, días, noches, actividades, destacado, estado
    (
        "Cali Salsa y Sabor",
        "pacifico",
        ["Santiago de Cali"],
        1290000,
        4,
        3,
        ["Tour de salsa y cultura caleña", "Ascenso al cerro de las Tres Cruces"],
        True,
        Paquete.PUBLICADO,
    ),
    (
        "Ballenas en Juanchaco y Ladrilleros",
        "pacifico",
        ["Juanchaco y Ladrilleros"],
        1750000,
        4,
        3,
        ["Avistamiento de ballenas jorobadas", "Tarde en playa Ladrilleros"],
        True,
        Paquete.PUBLICADO,
    ),
    (
        "San Cipriano: selva y río",
        "pacifico",
        ["San Cipriano"],
        590000,
        2,
        1,
        ["Viaje en brujita por la selva", "Baño en las piscinas naturales del río"],
        False,
        Paquete.PUBLICADO,
    ),
    (
        "Madrevieja Videles: aves y humedal",
        "pacifico",
        ["Madrevieja Videles"],
        480000,
        2,
        1,
        ["Avistamiento de aves en el humedal", "Almuerzo típico en finca de Guacarí"],
        False,
        Paquete.PUBLICADO,
    ),
    (
        "Ruta del Café y sabores de Ginebra",
        "cordillera",
        ["Ginebra"],
        690000,
        3,
        2,
        ["Caminata por el río Guabas", "Tour de café y sancocho en Ginebra"],
        True,
        Paquete.PUBLICADO,
    ),
    (
        "Buga y Lago Calima",
        "cordillera",
        ["Guadalajara de Buga", "Lago Calima"],
        1380000,
        4,
        3,
        [
            "Recorrido por la Basílica y el centro histórico",
            "Ruta del manjar blanco bugueño",
            "Clase de kitesurf en el Lago Calima",
        ],
        True,
        Paquete.PUBLICADO,
    ),
    (
        "Parapente en Roldanillo",
        "cordillera",
        ["Roldanillo"],
        650000,
        3,
        2,
        ["Vuelo en parapente sobre Roldanillo", "Visita al Museo Rayo"],
        False,
        Paquete.PUBLICADO,
    ),
    (
        "El Cerrito y la ruta de María",
        "cordillera",
        ["El Cerrito y Hacienda El Paraíso"],
        390000,
        2,
        1,
        ["Visita a la Hacienda El Paraíso"],
        False,
        Paquete.PUBLICADO,
    ),
    (
        "Farallones de Cali: bosque de niebla",
        "cordillera",
        ["Farallones de Cali"],
        520000,
        2,
        1,
        ["Ruta a las cascadas de Pance"],
        True,
        Paquete.PUBLICADO,
    ),
    (
        "Lago Calima Express (borrador)",
        "cordillera",
        ["Lago Calima"],
        350000,
        2,
        1,
        ["Paseo en lancha por el Lago Calima"],
        False,
        Paquete.BORRADOR,
    ),
]

FAQS = [
    (
        "¿Cuáles son las formas de pago?",
        "Puedes pagar en línea con tarjeta de crédito o débito, PSE o Nequi a través de nuestra pasarela segura Wompi. También puedes coordinar el pago directamente con el operador.",
        "pago, pagar, formas de pago, tarjeta, pse, nequi",
        "Pagos",
    ),
    (
        "¿Puedo cancelar mi reserva?",
        "Sí. Mientras la reserva esté pendiente o confirmada puedes cancelarla desde tu panel. Si ya está pagada, comunícate con el operador para gestionar el reembolso según sus políticas.",
        "cancelar, cancelacion, reembolso, devolucion",
        "Reservas",
    ),
    (
        "¿Qué documentos necesito para viajar?",
        "Para viajes nacionales necesitas tu documento de identidad. Para Juanchaco y Ladrilleros se llega en lancha desde Buenaventura: lleva tu documento a mano. Los menores deben viajar con registro civil.",
        "documentos, cedula, pasaporte, requisitos, tarjeta de turismo",
        "Viaje",
    ),
    (
        "¿Qué incluye un paquete?",
        "Cada paquete detalla lo que incluye: alojamiento, actividades, traslados y alimentación según el plan. Revisa las secciones 'Incluye' y 'No incluye' en el detalle del paquete.",
        "incluye, incluido, que trae, alimentacion",
        "Paquetes",
    ),
    (
        "¿Cuál es la diferencia entre reserva individual y grupal?",
        "Las reservas de 1 a 5 personas son individuales. Desde 6 personas la reserva es grupal y debes indicar el nombre del grupo.",
        "grupal, grupo, individual, personas",
        "Reservas",
    ),
    (
        "¿Los niños pagan?",
        "Los niños pagan la tarifa del paquete como cualquier viajero, salvo que el operador indique una tarifa especial. Consulta con el operador por WhatsApp.",
        "ninos, nino, menores, bebes",
        "Reservas",
    ),
    (
        "¿Para qué sirve el seguro de viaje?",
        "El seguro de viajero cubre asistencia médica, accidentes y otros imprevistos durante el viaje. Puedes agregarlo a cada viajero al reservar.",
        "seguro, asistencia medica, cobertura, accidente",
        "Seguros",
    ),
    (
        "¿Puedo viajar con mi mascota?",
        "Depende del paquete y del alojamiento. Escríbele al operador por WhatsApp antes de reservar para confirmar si admiten mascotas.",
        "mascota, perro, gato, mascotas",
        "Viaje",
    ),
    (
        "¿Cómo recupero mi contraseña?",
        "En la página de inicio de sesión pulsa '¿Olvidaste tu contraseña?' e ingresa tu correo. Te enviaremos un enlace válido por una hora.",
        "contrasena, clave, olvide, recuperar",
        "Cuenta",
    ),
    (
        "¿Cómo me registro como operador turístico?",
        "En el registro elige 'Operador turístico' e ingresa los datos de tu empresa (NIT y RNT). Un administrador revisará y aprobará tu cuenta.",
        "operador, empresa, agencia, registrar empresa, rnt",
        "Cuenta",
    ),
]

NOMBRES = [
    "Laura",
    "Andrés",
    "Camila",
    "Santiago",
    "Valentina",
    "Mateo",
    "Isabella",
    "Samuel",
    "Mariana",
    "Juan",
    "Daniela",
    "Felipe",
    "Sofía",
    "Nicolás",
    "Paula",
]
APELLIDOS = [
    "Gómez",
    "Martínez",
    "Rodríguez",
    "López",
    "Torres",
    "Ramírez",
    "Hernández",
    "Díaz",
    "Moreno",
    "Vargas",
    "Castro",
    "Rojas",
    "Ortiz",
    "Suárez",
]


class Command(BaseCommand):
    help = "Carga datos de demostración de SIGOT (destinos, paquetes, reservas, capacitaciones...)."

    def add_arguments(self, parser):
        parser.add_argument("--si-vacia", action="store_true", help="Solo carga datos si no existen destinos.")

    def handle(self, *args, **opciones):
        if opciones["si_vacia"] and Destino.objects.exists():
            self.stdout.write("La base de datos ya tiene información: no se cargaron datos demo.")
            return
        self.random = random.Random(2026)
        self.hoy = timezone.localdate()
        self.password = config("DEMO_PASSWORD", default="") or (
            "Sigot2026*" if settings.DEBUG else secrets.token_urlsafe(9)
        )
        self.whatsapp = config("WHATSAPP_CONTACTO", default="")
        with transaction.atomic():
            self.crear_usuarios()
            self.crear_catalogo()
            self.crear_paquetes()
            self.crear_ofertas()
            self.crear_reservas()
            self.crear_cotizaciones()
            self.crear_capacitaciones()
            self.crear_faqs()
        self.stdout.write(self.style.SUCCESS("Datos de demostración cargados."))
        self.stdout.write(
            f"Usuarios demo (contraseña: {self.password}):\n"
            "  admin@example.com (Administrador)\n"
            "  pacifico@example.com y cordillera@example.com (Operadores aprobados)\n"
            "  nuevo.operador@example.com (Operador pendiente de aprobación)\n"
            "  laura@example.com, andres@example.com, camila@example.com (Clientes)"
        )

    # --- Usuarios ---------------------------------------------------------
    def usuario(self, email, nombre, apellido, rol, documento, **extra):
        usuario, creado = Usuario.objects.get_or_create(
            email=email,
            defaults={
                "first_name": nombre,
                "last_name": apellido,
                "rol": Rol.objects.get(codigo=rol),
                "numero_documento": documento,
                "telefono": f"300{self.random.randint(1000000, 9999999)}",
                "acepta_tratamiento_datos": True,
                "fecha_aceptacion_datos": timezone.now(),
                **extra,
            },
        )
        if creado:
            usuario.set_password(self.password)
            usuario.save()
        return usuario

    def crear_usuarios(self):
        self.admin = self.usuario(
            "admin@example.com", "Administrador", "SIGOT", Rol.ADMIN, "1000000001", is_staff=True, is_superuser=True
        )
        empresas = [
            (
                "pacifico",
                "pacifico@example.com",
                "Carolina",
                "Mendoza",
                "Pacífico Travel S.A.S.",
                "900123456-1",
                "Cali",
                True,
            ),
            (
                "cordillera",
                "cordillera@example.com",
                "Julián",
                "Restrepo",
                "Cordillera Aventura Tours",
                "901234567-2",
                "Buga",
                True,
            ),
            (
                "nuevo",
                "nuevo.operador@example.com",
                "Ricardo",
                "Peña",
                "Viajes Horizonte Ltda.",
                "902345678-3",
                "Palmira",
                False,
            ),
        ]
        self.operadores = {}
        for indice, (clave, email, nombre, apellido, razon, nit, ciudad, aprobado) in enumerate(empresas, start=2):
            usuario = self.usuario(email, nombre, apellido, Rol.OPERADOR, f"100000000{indice}")
            operador, _ = OperadorTuristico.objects.get_or_create(
                usuario=usuario,
                defaults={
                    "razon_social": razon,
                    "nit": nit,
                    "rnt": f"RNT{self.random.randint(10000, 99999)}",
                    "ciudad": ciudad,
                    "descripcion": f"{razon} diseña experiencias auténticas por Colombia.",
                    "whatsapp": self.whatsapp,
                    "email_contacto": email,
                    "aprobado": aprobado,
                    "fecha_aprobacion": timezone.now() if aprobado else None,
                },
            )
            self.operadores[clave] = operador
        clientes = [
            ("laura", "Laura", "Gómez"),
            ("andres", "Andrés", "Martínez"),
            ("camila", "Camila", "Rodríguez"),
            ("santiago", "Santiago", "López"),
            ("valentina", "Valentina", "Torres"),
        ]
        self.clientes = [
            self.usuario(f"{clave}@example.com", nombre, apellido, Rol.CLIENTE, f"10200000{indice:02d}")
            for indice, (clave, nombre, apellido) in enumerate(clientes, start=1)
        ]

    # --- Catálogo ---------------------------------------------------------
    def crear_catalogo(self):
        categorias = {
            nombre: Categoria.objects.get_or_create(nombre=nombre, defaults={"icono": icono, "descripcion": desc})[0]
            for nombre, icono, desc in CATEGORIAS
        }
        self.destinos = {}
        for nombre, categoria, ciudad, depto, lat, lng, clima, epoca, destacado, corta in DESTINOS:
            destino, creado = Destino.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "categoria": categorias[categoria],
                    "ciudad": ciudad,
                    "departamento": depto,
                    "latitud": Decimal(lat),
                    "longitud": Decimal(lng),
                    "clima": clima,
                    "mejor_epoca": epoca,
                    "destacado": destacado,
                    "descripcion_corta": corta,
                    "descripcion": f"{corta} {nombre} es uno de los destinos favoritos del Valle del Cauca: ideal para "
                    "descubrir su cultura, su gastronomía y sus paisajes con la guía de operadores locales.",
                },
            )
            if creado:
                ImagenDestino.objects.create(
                    destino=destino, url_externa=foto(destino.slug), es_principal=True, descripcion=nombre
                )
                ImagenDestino.objects.create(destino=destino, url_externa=foto(f"{destino.slug}-2"), orden=1)
            self.destinos[nombre] = destino

        self.seguros = []
        for nombre, aseguradora, tipo, costo, valor, cobertura in [
            (
                "Asistencia Básica",
                "Protección Viajera S.A.",
                Seguro.POR_PERSONA_DIA,
                12000,
                30000000,
                "Asistencia médica por accidente o enfermedad, traslados médicos y orientación 24/7.",
            ),
            (
                "Asistencia Plus",
                "Protección Viajera S.A.",
                Seguro.POR_PERSONA_DIA,
                25000,
                80000000,
                "Todo lo de la Básica más odontología de urgencia, pérdida de equipaje y deportes de aventura.",
            ),
            (
                "Cancelación Flexible",
                "Aseguradora Horizonte",
                Seguro.POR_PERSONA,
                60000,
                5000000,
                "Reembolso del viaje por cancelación debida a enfermedad, calamidad doméstica o fuerza mayor.",
            ),
        ]:
            self.seguros.append(
                Seguro.objects.get_or_create(
                    nombre=nombre,
                    aseguradora=aseguradora,
                    defaults={
                        "tipo_cobro": tipo,
                        "costo": costo,
                        "valor_asegurado": valor,
                        "cobertura": cobertura,
                        "descripcion": cobertura,
                    },
                )[0]
            )

        self.hoteles = {}
        for destino_nombre, (nombre, estrellas, comodidades) in HOTELES.items():
            destino = self.destinos[destino_nombre]
            hotel, creado = Hotel.objects.get_or_create(
                nombre=nombre,
                destino=destino,
                defaults={
                    "estrellas": estrellas,
                    "comodidades": comodidades,
                    "direccion": f"Centro, {destino.ciudad}",
                    "imagen_externa": foto(f"hotel-{destino.slug}"),
                    "descripcion": f"Alojamiento cómodo en {destino.ciudad}.",
                },
            )
            if creado:
                base = 150000 + estrellas * 60000
                TarifaHotel.objects.create(
                    hotel=hotel,
                    tipo_habitacion=TarifaHotel.DOBLE,
                    capacidad=2,
                    precio_noche=base,
                    habitaciones_disponibles=12,
                )
                TarifaHotel.objects.create(
                    hotel=hotel,
                    tipo_habitacion=TarifaHotel.FAMILIAR,
                    capacidad=4,
                    precio_noche=int(base * 1.6),
                    habitaciones_disponibles=6,
                )
            self.hoteles[destino_nombre] = hotel

        self.actividades = {}
        for nombre, destino_nombre, tipo, precio, minutos, hora in ACTIVIDADES:
            self.actividades[nombre] = Actividad.objects.get_or_create(
                nombre=nombre,
                destino=self.destinos[destino_nombre],
                defaults={
                    "tipo": tipo,
                    "precio": precio,
                    "duracion_minutos": minutos,
                    "hora_inicio": hora,
                    "cupo_maximo": 25,
                    "horario": "Todos los días",
                    "imagen_externa": foto(slugify(f"act-{nombre}")),
                    "descripcion": f"{nombre} con guía local certificado.",
                    "incluye": "Guía, transporte local e hidratación.",
                },
            )[0]

    # --- Paquetes ---------------------------------------------------------
    def crear_paquetes(self):
        self.paquetes = {}
        for nombre, operador, destinos, precio, dias, noches, actividades, destacado, estado in PAQUETES:
            paquete, creado = Paquete.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "operador": self.operadores[operador],
                    "precio_persona": precio,
                    "duracion_dias": dias,
                    "noches": noches,
                    "descripcion_corta": f"{dias} días y {noches} noches para vivir {', '.join(destinos)}.",
                    "descripcion": f"Disfruta {nombre}: un plan pensado para conocer lo mejor de {', '.join(destinos)} "
                    "con alojamiento seleccionado, actividades guiadas y asistencia permanente.",
                    "incluye": "Alojamiento con desayuno\nTraslados aeropuerto - hotel - aeropuerto\nActividades descritas en el itinerario\nGuía local",
                    "no_incluye": "Tiquetes aéreos\nAlmuerzos y cenas no especificados\nGastos personales",
                    "recomendaciones": "Lleva bloqueador solar, ropa cómoda y tu documento de identidad.",
                    "estado": estado,
                    "destacado": destacado,
                },
            )
            self.paquetes[nombre] = paquete
            if not creado:
                continue
            paquete.destinos.set([self.destinos[d] for d in destinos])
            paquete.actividades.set([self.actividades[a] for a in actividades])
            paquete.seguros.set(self.seguros if precio > 1500000 else self.seguros[:2])
            noches_restantes = noches
            for orden, destino in enumerate(destinos):
                noches_hotel = noches_restantes if orden == len(destinos) - 1 else max(noches_restantes - 1, 1)
                if noches_hotel > 0:
                    PaqueteHotel.objects.create(
                        paquete=paquete, hotel=self.hoteles[destino], noches=noches_hotel, orden=orden
                    )
                    noches_restantes -= noches_hotel
            ImagenPaquete.objects.create(
                paquete=paquete, url_externa=foto(f"paquete-{paquete.slug}"), es_principal=True
            )
            ImagenPaquete.objects.create(paquete=paquete, url_externa=foto(f"paquete-{paquete.slug}-2"), orden=1)
            for dias_adelante in (-75, -40, 12, 26, 41, 60, 85):
                SalidaPaquete.objects.create(
                    paquete=paquete,
                    fecha_salida=self.hoy + timedelta(days=dias_adelante),
                    cupos_totales=24,
                    cupos_disponibles=24,
                )
            self.crear_itinerario(paquete, destinos)

    def crear_itinerario(self, paquete, destinos):
        itinerario = Itinerario.objects.create(
            paquete=paquete, descripcion_general=f"Recorrido día a día de {paquete.nombre}."
        )
        actividades = list(paquete.actividades.all())
        hoteles = list(paquete.paquete_hoteles.select_related("hotel"))
        hotel = hoteles[0].hotel if hoteles else None
        for numero in range(1, paquete.duracion_dias + 1):
            ultimo = numero == paquete.duracion_dias
            if numero == 1:
                titulo = f"Llegada a {destinos[0]}"
            elif ultimo:
                titulo = "Regreso a casa"
            else:
                titulo = f"Explorando {destinos[min(numero - 1, len(destinos) - 1)]}"
            dia = ItinerarioDia.objects.create(
                itinerario=itinerario,
                numero_dia=numero,
                titulo=titulo,
                descripcion="Día lleno de experiencias con acompañamiento de nuestro guía.",
                hotel=None if ultimo else hotel,
            )
            if numero == 1:
                ItinerarioItem.objects.create(
                    dia=dia,
                    hora_inicio=time(10, 0),
                    duracion_minutos=90,
                    titulo="Recepción y traslado al hotel",
                    destino=self.destinos[destinos[0]],
                )
                ItinerarioItem.objects.create(
                    dia=dia,
                    hora_inicio=time(19, 0),
                    duracion_minutos=120,
                    titulo="Cena de bienvenida",
                    lugar="Restaurante típico",
                )
            elif ultimo:
                ItinerarioItem.objects.create(
                    dia=dia, hora_inicio=time(8, 0), duracion_minutos=60, titulo="Desayuno y check-out"
                )
                ItinerarioItem.objects.create(
                    dia=dia, hora_inicio=time(11, 0), duracion_minutos=90, titulo="Traslado al aeropuerto o terminal"
                )
            else:
                actividad = actividades[(numero - 2) % len(actividades)] if actividades else None
                if actividad:
                    ItinerarioItem.objects.create(
                        dia=dia,
                        hora_inicio=actividad.hora_inicio or time(9, 0),
                        duracion_minutos=actividad.duracion_minutos,
                        titulo=actividad.nombre,
                        actividad=actividad,
                        destino=actividad.destino,
                    )
                ItinerarioItem.objects.create(
                    dia=dia,
                    hora_inicio=time(20, 0),
                    duracion_minutos=90,
                    titulo="Tiempo libre",
                    lugar="Centro de la ciudad",
                )

    # --- Ofertas ----------------------------------------------------------
    def crear_ofertas(self):
        ofertas = [
            (
                "Temporada de ballenas -15%",
                Oferta.PORCENTAJE,
                15,
                -5,
                40,
                ["Cali Salsa y Sabor", "Ballenas en Juanchaco y Ladrilleros"],
                True,
            ),
            (
                "Café de temporada: $100.000 menos",
                Oferta.VALOR_FIJO,
                100000,
                -3,
                30,
                ["Ruta del Café y sabores de Ginebra"],
                True,
            ),
            ("Puente festivo -10%", Oferta.PORCENTAJE, 10, 30, 45, ["Buga y Lago Calima"], False),
            ("Black Friday -20%", Oferta.PORCENTAJE, 20, -60, -50, ["San Cipriano: selva y río"], False),
        ]
        for titulo, tipo, valor, inicio, fin, paquetes, destacada in ofertas:
            oferta, creada = Oferta.objects.get_or_create(
                titulo=titulo,
                defaults={
                    "tipo_descuento": tipo,
                    "valor": valor,
                    "fecha_inicio": self.hoy + timedelta(days=inicio),
                    "fecha_fin": self.hoy + timedelta(days=fin),
                    "destacada": destacada,
                    "descripcion": "Promoción por tiempo limitado.",
                    "imagen_externa": foto(f"oferta-{valor}"),
                },
            )
            if creada:
                oferta.paquetes.set([self.paquetes[p] for p in paquetes])

    # --- Reservas ---------------------------------------------------------
    def viajeros_aleatorios(self, cantidad):
        return [
            {
                "nombres": self.random.choice(NOMBRES),
                "apellidos": f"{self.random.choice(APELLIDOS)} {self.random.choice(APELLIDOS)}",
                "tipo_documento": "CC",
                "numero_documento": str(self.random.randint(10000000, 1099999999)),
                "es_titular": i == 0,
            }
            for i in range(cantidad)
        ]

    def reservar(self, cliente, paquete, personas, estado, dias_atras, salida_indice=None, con_seguro=False):
        salidas = list(paquete.salidas.order_by("fecha_salida"))
        if salida_indice is None:
            if estado == Reserva.COMPLETADA:
                salida_indice = 0 if dias_atras > 75 else 1  # salidas pasadas: hace 75 y 40 días
            else:
                salida_indice = self.random.randint(2, len(salidas) - 1)
        salida = salidas[salida_indice]
        seguro = self.seguros[0] if con_seguro else None
        valores = calcular_valores(paquete, personas, [[seguro]] * personas if seguro else None)
        tipo = Reserva.GRUPAL if personas >= settings.SIGOT["MIN_PERSONAS_GRUPO"] else Reserva.INDIVIDUAL
        reserva = Reserva.objects.create(
            codigo=generar_codigo("RES"),
            cliente=cliente,
            salida=salida,
            tipo=tipo,
            nombre_grupo=f"Grupo {cliente.last_name}" if tipo == Reserva.GRUPAL else "",
            num_personas=personas,
            precio_persona=valores["precio_persona"],
            subtotal=valores["subtotal"],
            descuento=valores["descuento"],
            total_seguros=valores["total_seguros"],
            total=valores["total"],
            oferta=valores["oferta"],
            estado=estado,
            creada_por=cliente,
        )
        for datos in self.viajeros_aleatorios(personas):
            viajero = Viajero.objects.create(reserva=reserva, **datos)
            if seguro:
                SeguroViajero.objects.create(
                    viajero=viajero, seguro=seguro, costo_aplicado=seguro.calcular_costo(paquete.duracion_dias)
                )
        if estado != Reserva.CANCELADA:
            salida.cupos_disponibles -= personas
            salida.save(update_fields=["cupos_disponibles"])
        HistorialEstadoReserva.objects.create(
            reserva=reserva, estado_nuevo=Reserva.PENDIENTE, usuario=cliente, comentario="Reserva creada"
        )
        if estado != Reserva.PENDIENTE:
            HistorialEstadoReserva.objects.create(
                reserva=reserva,
                estado_anterior=Reserva.PENDIENTE,
                estado_nuevo=estado,
                comentario="Datos de demostración",
            )
        if estado in (Reserva.PAGADA, Reserva.COMPLETADA):
            Pago.objects.create(
                reserva=reserva,
                referencia=f"{reserva.codigo}-DEMO",
                monto_centavos=int(reserva.total * 100),
                proveedor=Pago.WOMPI,
                estado=Pago.APROBADO,
                metodo_pago=self.random.choice(["CARD", "PSE", "NEQUI"]),
                transaccion_id=f"demo-{secrets.token_hex(4)}",
            )
        Reserva.objects.filter(pk=reserva.pk).update(creado=timezone.now() - timedelta(days=dias_atras))

    def crear_reservas(self):
        if Reserva.objects.exists():
            return
        plan = [
            (0, "Cali Salsa y Sabor", 2, Reserva.COMPLETADA, 300),
            (1, "Ruta del Café y sabores de Ginebra", 3, Reserva.COMPLETADA, 270),
            (2, "Buga y Lago Calima", 2, Reserva.COMPLETADA, 240),
            (3, "Ballenas en Juanchaco y Ladrilleros", 4, Reserva.COMPLETADA, 210),
            (4, "Parapente en Roldanillo", 6, Reserva.COMPLETADA, 180),
            (0, "El Cerrito y la ruta de María", 2, Reserva.COMPLETADA, 150),
            (1, "Cali Salsa y Sabor", 2, Reserva.COMPLETADA, 120),
            (2, "Farallones de Cali: bosque de niebla", 2, Reserva.COMPLETADA, 95),
            (3, "San Cipriano: selva y río", 3, Reserva.CANCELADA, 80),
            (4, "Madrevieja Videles: aves y humedal", 2, Reserva.COMPLETADA, 60),
            (0, "Buga y Lago Calima", 8, Reserva.PAGADA, 45),
            (1, "Ballenas en Juanchaco y Ladrilleros", 2, Reserva.PAGADA, 30),
            (2, "Ruta del Café y sabores de Ginebra", 2, Reserva.PAGADA, 20),
            (3, "Cali Salsa y Sabor", 4, Reserva.CONFIRMADA, 12),
            (4, "Farallones de Cali: bosque de niebla", 2, Reserva.PAGADA, 8),
            (0, "Parapente en Roldanillo", 3, Reserva.PENDIENTE, 4),
            (1, "San Cipriano: selva y río", 2, Reserva.PENDIENTE, 2),
            (2, "Cali Salsa y Sabor", 6, Reserva.PENDIENTE, 1),
            (3, "El Cerrito y la ruta de María", 2, Reserva.CANCELADA, 1),
        ]
        for cliente, paquete, personas, estado, dias in plan:
            self.reservar(
                self.clientes[cliente], self.paquetes[paquete], personas, estado, dias, con_seguro=personas <= 3
            )

    def crear_cotizaciones(self):
        if Cotizacion.objects.exists():
            return
        for operador, paquete, cliente, email, personas, estado in [
            (
                "pacifico",
                "Cali Salsa y Sabor",
                "Empresa Soluciones del Valle",
                "eventos@example.com",
                12,
                Cotizacion.ENVIADA,
            ),
            (
                "pacifico",
                "Ballenas en Juanchaco y Ladrilleros",
                "Laura Gómez",
                "laura@example.com",
                2,
                Cotizacion.BORRADOR,
            ),
            (
                "cordillera",
                "Buga y Lago Calima",
                "Colegio San José - Grado 11",
                "rectoria@example.com",
                25,
                Cotizacion.ACEPTADA,
            ),
        ]:
            paquete_obj = self.paquetes[paquete]
            valores = calcular_valores(paquete_obj, personas, [[self.seguros[0]]] * personas)
            Cotizacion.objects.create(
                codigo=generar_codigo("COT"),
                operador=self.operadores[operador],
                paquete=paquete_obj,
                salida=paquete_obj.salidas.filter(fecha_salida__gt=self.hoy).first(),
                nombre_cliente=cliente,
                email_cliente=email,
                num_personas=personas,
                seguro=self.seguros[0],
                precio_persona=valores["precio_persona"],
                subtotal=valores["subtotal"],
                descuento=valores["descuento"],
                total_seguros=valores["total_seguros"],
                total=valores["total"],
                vigencia_hasta=self.hoy + timedelta(days=15),
                estado=estado,
                creada_por=self.operadores[operador].usuario,
            )

    # --- Capacitaciones y chatbot -------------------------------------------
    def crear_capacitaciones(self):
        if Capacitacion.objects.exists():
            return
        operadores = [o.usuario for o in self.operadores.values()]
        datos = [
            (
                "Servicio al cliente en turismo",
                Capacitacion.VIRTUAL,
                Capacitacion.OPERADORES,
                -20,
                Capacitacion.FINALIZADA,
                operadores[:2],
                [True, True],
            ),
            (
                "Turismo sostenible y responsable",
                Capacitacion.PRESENCIAL,
                Capacitacion.TODOS,
                -8,
                Capacitacion.FINALIZADA,
                operadores[:2] + self.clientes[:3],
                [True, False, True, True, False],
            ),
            (
                "Marketing digital para operadores",
                Capacitacion.VIRTUAL,
                Capacitacion.OPERADORES,
                12,
                Capacitacion.PROGRAMADA,
                operadores[1:2],
                [],
            ),
            (
                "Viaja seguro: consejos para turistas",
                Capacitacion.VIRTUAL,
                Capacitacion.CLIENTES,
                20,
                Capacitacion.PROGRAMADA,
                self.clientes[:2],
                [],
            ),
        ]
        for titulo, modalidad, publico, dias, estado, participantes, asistencia in datos:
            capacitacion = Capacitacion.objects.create(
                titulo=titulo,
                descripcion=f"Capacitación: {titulo.lower()}.",
                instructor="Equipo académico SIGOT",
                modalidad=modalidad,
                lugar="Auditorio Cámara de Comercio de Cali" if modalidad == Capacitacion.PRESENCIAL else "",
                enlace="https://meet.google.com/" if modalidad == Capacitacion.VIRTUAL else "",
                fecha=self.hoy + timedelta(days=dias),
                hora_inicio=time(9, 0),
                hora_fin=time(12, 0),
                cupo=30,
                dirigida_a=publico,
                estado=estado,
                creada_por=self.admin,
            )
            for indice, usuario in enumerate(participantes):
                Participante.objects.create(
                    capacitacion=capacitacion, usuario=usuario, asistio=asistencia[indice] if asistencia else None
                )

    def crear_faqs(self):
        for orden, (pregunta, respuesta, claves, categoria) in enumerate(FAQS):
            PreguntaFrecuente.objects.get_or_create(
                pregunta=pregunta,
                defaults={"respuesta": respuesta, "palabras_clave": claves, "categoria": categoria, "orden": orden},
            )
