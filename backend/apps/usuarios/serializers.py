from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.comun.utils import url_absoluta
from apps.comun.validators import VALIDADORES_IMAGEN, validar_documento

from .models import TIPOS_DOCUMENTO, OperadorTuristico, Rol, Usuario
from .permisos import PERMISOS


def validar_password(password, usuario=None, campo="password"):
    try:
        password_validation.validate_password(password, usuario)
    except DjangoValidationError as error:
        raise serializers.ValidationError({campo: list(error.messages)}) from error


def validar_documento_unico(tipo, numero, excluir_pk=None):
    if not numero:
        return
    existe = Usuario.objects.filter(tipo_documento=tipo, numero_documento=numero).exclude(pk=excluir_pk).exists()
    if existe:
        raise serializers.ValidationError({"numero_documento": "Ya existe un usuario con este documento."})


class RolSerializer(serializers.ModelSerializer):
    permisos_detalle = serializers.SerializerMethodField()
    total_usuarios = serializers.SerializerMethodField()

    class Meta:
        model = Rol
        fields = ["id", "codigo", "nombre", "descripcion", "permisos", "permisos_detalle", "total_usuarios"]
        read_only_fields = ["codigo"]

    def get_permisos_detalle(self, obj):
        return [{"codigo": p, "descripcion": PERMISOS[p]} for p in obj.lista_permisos()]

    def get_total_usuarios(self, obj):
        return obj.usuarios.filter(is_active=True).count()

    def validate_permisos(self, valor):
        if not isinstance(valor, list):
            raise serializers.ValidationError("Debe enviar una lista de permisos.")
        invalidos = [p for p in valor if p not in PERMISOS]
        if invalidos:
            raise serializers.ValidationError(f"Permisos inexistentes: {', '.join(invalidos)}")
        return sorted(set(valor))

    def validate(self, attrs):
        if self.instance and self.instance.codigo == Rol.ADMIN and "permisos" in attrs:
            raise serializers.ValidationError({"permisos": "El rol Administrador siempre tiene todos los permisos."})
        return attrs


class OperadorSerializer(serializers.ModelSerializer):
    """Datos de la empresa del operador (vista del propio operador y del administrador)."""

    logo = serializers.ImageField(write_only=True, required=False, allow_null=True, validators=VALIDADORES_IMAGEN)
    logo_url = serializers.SerializerMethodField()
    usuario_email = serializers.EmailField(source="usuario.email", read_only=True)
    usuario_nombre = serializers.CharField(source="usuario.nombre_completo", read_only=True)
    total_paquetes = serializers.SerializerMethodField()
    nit = serializers.CharField(
        max_length=20,
        validators=[UniqueValidator(OperadorTuristico.objects.all(), message="Ya existe un operador con este NIT.")],
    )

    class Meta:
        model = OperadorTuristico
        fields = [
            "id",
            "razon_social",
            "nit",
            "rnt",
            "descripcion",
            "telefono",
            "whatsapp",
            "email_contacto",
            "direccion",
            "ciudad",
            "sitio_web",
            "logo",
            "logo_url",
            "aprobado",
            "fecha_aprobacion",
            "usuario",
            "usuario_email",
            "usuario_nombre",
            "total_paquetes",
            "creado",
        ]
        read_only_fields = ["aprobado", "fecha_aprobacion", "usuario", "creado"]

    def get_logo_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.logo)

    def get_total_paquetes(self, obj):
        return obj.paquetes.count()

    def validate_nit(self, valor):
        OperadorTuristico._meta.get_field("nit").run_validators(valor)
        return valor


class OperadorPublicoSerializer(serializers.ModelSerializer):
    """Datos del operador visibles para cualquier visitante."""

    logo_url = serializers.SerializerMethodField()

    class Meta:
        model = OperadorTuristico
        fields = ["id", "razon_social", "descripcion", "ciudad", "whatsapp", "sitio_web", "rnt", "logo_url"]

    def get_logo_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.logo)


class EmpresaRegistroSerializer(serializers.ModelSerializer):
    nit = serializers.CharField(
        max_length=20,
        validators=[UniqueValidator(OperadorTuristico.objects.all(), message="Ya existe un operador con este NIT.")],
    )

    class Meta:
        model = OperadorTuristico
        fields = ["razon_social", "nit", "rnt", "telefono", "whatsapp", "email_contacto", "ciudad", "descripcion"]

    def validate_nit(self, valor):
        OperadorTuristico._meta.get_field("nit").run_validators(valor)
        return valor


class UsuarioSerializer(serializers.ModelSerializer):
    """Perfil del usuario autenticado (lectura y edición de sus propios datos)."""

    foto = serializers.ImageField(write_only=True, required=False, allow_null=True, validators=VALIDADORES_IMAGEN)
    foto_url = serializers.SerializerMethodField()
    rol = serializers.CharField(source="codigo_rol", read_only=True)
    rol_nombre = serializers.SerializerMethodField()
    permisos = serializers.SerializerMethodField()
    operador = serializers.SerializerMethodField()
    numero_documento = serializers.CharField(
        max_length=20, required=False, allow_blank=True, allow_null=True, validators=[validar_documento]
    )

    class Meta:
        model = Usuario
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "nombre_completo",
            "tipo_documento",
            "numero_documento",
            "telefono",
            "foto",
            "foto_url",
            "rol",
            "rol_nombre",
            "permisos",
            "operador",
            "is_active",
            "date_joined",
            "last_login",
        ]
        read_only_fields = ["email", "is_active", "date_joined", "last_login"]
        validators = []

    def get_foto_url(self, obj):
        return url_absoluta(self.context.get("request"), obj.foto)

    def get_rol_nombre(self, obj):
        return obj.rol.nombre if obj.rol_id else None

    def get_permisos(self, obj):
        return obj.permisos()

    def get_operador(self, obj):
        perfil = obj.perfil_operador
        if not perfil:
            return None
        return {"id": perfil.id, "razon_social": perfil.razon_social, "aprobado": perfil.aprobado}

    def validate_numero_documento(self, valor):
        return valor or None

    def validate(self, attrs):
        instancia = self.instance
        tipo = attrs.get("tipo_documento", getattr(instancia, "tipo_documento", "CC"))
        numero = attrs.get("numero_documento", getattr(instancia, "numero_documento", None))
        validar_documento_unico(tipo, numero, excluir_pk=getattr(instancia, "pk", None))
        return attrs


class UsuarioAdminSerializer(UsuarioSerializer):
    """Gestión de usuarios por parte del administrador."""

    email = serializers.EmailField(
        validators=[
            UniqueValidator(Usuario.objects.all(), message="Ya existe una cuenta con este correo.", lookup="iexact")
        ]
    )
    rol = serializers.SlugRelatedField(slug_field="codigo", queryset=Rol.objects.all())
    password = serializers.CharField(write_only=True, required=False, style={"input_type": "password"})

    class Meta(UsuarioSerializer.Meta):
        fields = UsuarioSerializer.Meta.fields + ["password", "is_staff"]
        read_only_fields = ["date_joined", "last_login", "is_staff"]

    def validate_email(self, valor):
        return valor.lower().strip()

    def validate(self, attrs):
        attrs = super().validate(attrs)
        request = self.context.get("request")
        if self.instance is None and not attrs.get("password"):
            raise serializers.ValidationError({"password": "La contraseña es obligatoria para crear el usuario."})
        if attrs.get("password"):
            validar_password(
                attrs["password"], Usuario(email=attrs.get("email", ""), first_name=attrs.get("first_name", ""))
            )
        if self.instance is not None and request is not None and self.instance == request.user:
            if attrs.get("is_active") is False:
                raise serializers.ValidationError({"is_active": "No puede desactivar su propia cuenta."})
            nuevo_rol = attrs.get("rol")
            if nuevo_rol and nuevo_rol.codigo != Rol.ADMIN:
                raise serializers.ValidationError({"rol": "No puede quitarse a sí mismo el rol de administrador."})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        return Usuario.objects.create_user(password=password, **validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class RegistroSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        validators=[
            UniqueValidator(Usuario.objects.all(), message="Ya existe una cuenta con este correo.", lookup="iexact")
        ]
    )
    tipo_documento = serializers.ChoiceField(choices=TIPOS_DOCUMENTO, default="CC")
    numero_documento = serializers.CharField(max_length=20, validators=[validar_documento])
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    password_confirmacion = serializers.CharField(write_only=True, style={"input_type": "password"})
    tipo_cuenta = serializers.ChoiceField(
        choices=[(Rol.CLIENTE, "Cliente"), (Rol.OPERADOR, "Operador turístico")], default=Rol.CLIENTE
    )
    acepta_tratamiento_datos = serializers.BooleanField()
    empresa = EmpresaRegistroSerializer(required=False)

    class Meta:
        model = Usuario
        fields = [
            "email",
            "first_name",
            "last_name",
            "tipo_documento",
            "numero_documento",
            "telefono",
            "password",
            "password_confirmacion",
            "tipo_cuenta",
            "acepta_tratamiento_datos",
            "empresa",
        ]
        validators = []

    def validate_email(self, valor):
        return valor.lower().strip()

    def validate_acepta_tratamiento_datos(self, valor):
        if not valor:
            raise serializers.ValidationError("Debe aceptar la política de tratamiento de datos personales.")
        return valor

    def validate_password_confirmacion(self, valor):
        # Se valida a nivel de campo para mostrar este error junto con los demás del formulario
        if valor != self.initial_data.get("password"):
            raise serializers.ValidationError("Las contraseñas no coinciden.")
        return valor

    def validate(self, attrs):
        attrs.pop("password_confirmacion", None)
        validar_password(
            attrs["password"],
            Usuario(email=attrs["email"], first_name=attrs.get("first_name", ""), last_name=attrs.get("last_name", "")),
        )
        if attrs.get("tipo_cuenta") == Rol.OPERADOR and not attrs.get("empresa"):
            raise serializers.ValidationError({"empresa": "Los operadores deben registrar los datos de su empresa."})
        validar_documento_unico(attrs.get("tipo_documento", "CC"), attrs.get("numero_documento"))
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        empresa = validated_data.pop("empresa", None)
        tipo_cuenta = validated_data.pop("tipo_cuenta", Rol.CLIENTE)
        validated_data.pop("acepta_tratamiento_datos")
        password = validated_data.pop("password")
        usuario = Usuario.objects.create_user(
            password=password,
            rol=Rol.objects.get(codigo=tipo_cuenta),
            acepta_tratamiento_datos=True,
            fecha_aceptacion_datos=timezone.now(),
            **validated_data,
        )
        if tipo_cuenta == Rol.OPERADOR and empresa:
            OperadorTuristico.objects.create(usuario=usuario, **empresa)
        return usuario


class LoginSerializer(TokenObtainPairSerializer):
    """Inicio de sesión con correo y contraseña. Devuelve tokens JWT y los datos del usuario."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["rol"] = user.codigo_rol
        token["nombre"] = user.nombre_completo
        return token

    def validate(self, attrs):
        attrs[self.username_field] = (attrs.get(self.username_field) or "").lower().strip()
        datos = super().validate(attrs)
        datos["usuario"] = UsuarioSerializer(self.user, context=self.context).data
        return datos


class CambiarPasswordSerializer(serializers.Serializer):
    password_actual = serializers.CharField(write_only=True)
    password_nueva = serializers.CharField(write_only=True)
    password_confirmacion = serializers.CharField(write_only=True)

    def validate(self, attrs):
        usuario = self.context["request"].user
        if not usuario.check_password(attrs["password_actual"]):
            raise serializers.ValidationError({"password_actual": "La contraseña actual no es correcta."})
        if attrs["password_nueva"] != attrs["password_confirmacion"]:
            raise serializers.ValidationError({"password_confirmacion": "Las contraseñas no coinciden."})
        validar_password(attrs["password_nueva"], usuario, campo="password_nueva")
        return attrs


class SolicitarRecuperacionSerializer(serializers.Serializer):
    email = serializers.EmailField()


class ConfirmarRecuperacionSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(write_only=True)
    password_confirmacion = serializers.CharField(write_only=True)

    def validate(self, attrs):
        from django.contrib.auth.tokens import default_token_generator
        from django.utils.encoding import force_str
        from django.utils.http import urlsafe_base64_decode

        error = serializers.ValidationError("El enlace de recuperación no es válido o ya expiró. Solicite uno nuevo.")
        try:
            usuario = Usuario.objects.get(pk=force_str(urlsafe_base64_decode(attrs["uid"])), is_active=True)
        except (TypeError, ValueError, OverflowError, Usuario.DoesNotExist):
            raise error from None
        if not default_token_generator.check_token(usuario, attrs["token"]):
            raise error
        if attrs["password"] != attrs["password_confirmacion"]:
            raise serializers.ValidationError({"password_confirmacion": "Las contraseñas no coinciden."})
        validar_password(attrs["password"], usuario)
        attrs["usuario"] = usuario
        return attrs


class UsuarioResumenSerializer(serializers.ModelSerializer):
    """Datos básicos de un usuario para mostrar dentro de otros recursos."""

    rol = serializers.CharField(source="codigo_rol", read_only=True)

    class Meta:
        model = Usuario
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "nombre_completo",
            "tipo_documento",
            "numero_documento",
            "telefono",
            "rol",
        ]


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
