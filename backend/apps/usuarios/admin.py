from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm

from .models import OperadorTuristico, Rol, Usuario


class UsuarioCreacionForm(AdminUserCreationForm):
    class Meta:
        model = Usuario
        fields = ("email", "first_name", "last_name", "rol")


class UsuarioCambioForm(UserChangeForm):
    class Meta:
        model = Usuario
        fields = "__all__"


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    form = UsuarioCambioForm
    add_form = UsuarioCreacionForm
    ordering = ["email"]
    list_display = ["email", "first_name", "last_name", "rol", "is_active", "date_joined"]
    list_filter = ["rol", "is_active", "is_staff"]
    search_fields = ["email", "first_name", "last_name", "numero_documento"]
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Datos personales",
            {"fields": ("first_name", "last_name", "tipo_documento", "numero_documento", "telefono", "foto")},
        ),
        ("Rol y acceso", {"fields": ("rol", "is_active", "is_staff", "is_superuser")}),
        ("Tratamiento de datos", {"fields": ("acepta_tratamiento_datos", "fecha_aceptacion_datos")}),
        ("Fechas", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "first_name", "last_name", "rol", "usable_password", "password1", "password2"),
            },
        ),
    )


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ["codigo", "nombre"]


@admin.register(OperadorTuristico)
class OperadorAdmin(admin.ModelAdmin):
    list_display = ["razon_social", "nit", "ciudad", "aprobado", "creado"]
    list_filter = ["aprobado", "ciudad"]
    search_fields = ["razon_social", "nit", "usuario__email"]
