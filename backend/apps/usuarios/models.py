from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ObjectDoesNotExist
from django.db import models

from apps.comun.models import ModeloBase
from apps.comun.validators import (
    VALIDADORES_IMAGEN,
    validar_documento,
    validar_nit,
    validar_telefono,
    validar_whatsapp,
)

from .permisos import PERMISOS


class Rol(models.Model):
    ADMIN = "ADMIN"
    OPERADOR = "OPERADOR"
    CLIENTE = "CLIENTE"
    CODIGOS = [(ADMIN, "Administrador"), (OPERADOR, "Operador turístico"), (CLIENTE, "Cliente")]

    codigo = models.CharField(max_length=20, unique=True, choices=CODIGOS)
    nombre = models.CharField(max_length=60)
    descripcion = models.TextField(blank=True)
    permisos = models.JSONField(default=list, blank=True, help_text="Lista de códigos de permiso del rol.")

    class Meta:
        verbose_name = "rol"
        verbose_name_plural = "roles"
        ordering = ["id"]

    def __str__(self):
        return self.nombre

    def lista_permisos(self):
        if self.codigo == self.ADMIN:
            return list(PERMISOS)
        return [p for p in (self.permisos or []) if p in PERMISOS]


TIPOS_DOCUMENTO = [
    ("CC", "Cédula de ciudadanía"),
    ("CE", "Cédula de extranjería"),
    ("TI", "Tarjeta de identidad"),
    ("PA", "Pasaporte"),
    ("NIT", "NIT"),
]


class UsuarioManager(BaseUserManager):
    """El correo electrónico es el identificador de inicio de sesión."""

    use_in_migrations = True

    def _crear(self, email, password, **extra):
        if not email:
            raise ValueError("El correo electrónico es obligatorio.")
        usuario = self.model(email=self.normalize_email(email).lower(), **extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        if "rol" not in extra and "rol_id" not in extra:
            extra["rol"] = Rol.objects.get_or_create(codigo=Rol.CLIENTE, defaults={"nombre": "Cliente"})[0]
        return self._crear(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("rol", Rol.objects.get_or_create(codigo=Rol.ADMIN, defaults={"nombre": "Administrador"})[0])
        return self._crear(email, password, **extra)


class Usuario(AbstractUser):
    username = None
    email = models.EmailField("correo electrónico", unique=True)
    first_name = models.CharField("nombres", max_length=150)
    last_name = models.CharField("apellidos", max_length=150)
    tipo_documento = models.CharField(max_length=3, choices=TIPOS_DOCUMENTO, default="CC")
    numero_documento = models.CharField(max_length=20, blank=True, null=True, validators=[validar_documento])
    telefono = models.CharField(max_length=20, blank=True, validators=[validar_telefono])
    foto = models.ImageField(upload_to="usuarios/", blank=True, null=True, validators=VALIDADORES_IMAGEN)
    rol = models.ForeignKey(Rol, on_delete=models.PROTECT, related_name="usuarios", null=True, blank=True)
    acepta_tratamiento_datos = models.BooleanField("acepta tratamiento de datos", default=False)
    fecha_aceptacion_datos = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]
    objects = UsuarioManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
        ordering = ["-date_joined"]
        constraints = [
            models.UniqueConstraint(fields=["tipo_documento", "numero_documento"], name="usuario_documento_unico")
        ]

    def __str__(self):
        return f"{self.nombre_completo} <{self.email}>"

    @property
    def nombre_completo(self):
        return self.get_full_name() or self.email

    @property
    def codigo_rol(self):
        return self.rol.codigo if self.rol_id else None

    @property
    def es_admin(self):
        return self.is_superuser or self.codigo_rol == Rol.ADMIN

    @property
    def es_operador(self):
        return self.codigo_rol == Rol.OPERADOR

    @property
    def es_cliente(self):
        return self.codigo_rol == Rol.CLIENTE

    @property
    def perfil_operador(self):
        try:
            return self.operador
        except ObjectDoesNotExist:
            return None

    def permisos(self):
        if not self.is_active:
            return []
        if self.es_admin:
            return list(PERMISOS)
        return self.rol.lista_permisos() if self.rol_id else []

    def tiene_permiso(self, permiso: str) -> bool:
        return permiso in self.permisos()


class OperadorTuristico(ModeloBase):
    """Empresa turística. Debe ser aprobada por el administrador para publicar paquetes."""

    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name="operador")
    razon_social = models.CharField("razón social", max_length=150)
    nit = models.CharField("NIT", max_length=20, unique=True, validators=[validar_nit])
    rnt = models.CharField("Registro Nacional de Turismo", max_length=20, blank=True)
    descripcion = models.TextField("descripción", blank=True)
    telefono = models.CharField(max_length=20, blank=True, validators=[validar_telefono])
    whatsapp = models.CharField(max_length=15, blank=True, validators=[validar_whatsapp])
    email_contacto = models.EmailField("correo de contacto", blank=True)
    direccion = models.CharField("dirección", max_length=200, blank=True)
    ciudad = models.CharField(max_length=80, blank=True)
    sitio_web = models.URLField(blank=True)
    logo = models.ImageField(upload_to="operadores/", blank=True, null=True, validators=VALIDADORES_IMAGEN)
    aprobado = models.BooleanField(default=False)
    fecha_aprobacion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "operador turístico"
        verbose_name_plural = "operadores turísticos"
        ordering = ["razon_social"]

    def __str__(self):
        return self.razon_social
