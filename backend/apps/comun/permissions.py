"""
Control de acceso por rol.

Cada vista declara:
- permiso_lectura: None = lectura pública; "autenticado" = cualquier usuario con sesión;
  cualquier otro valor = código de permiso del rol (ej. "reportes.ver").
- permiso_escritura: código de permiso necesario para crear, editar o eliminar.
- propietario_de(obj): (opcional) devuelve el operador dueño del objeto. Un operador
  solo puede modificar lo que le pertenece; el administrador puede modificar todo.
"""

from rest_framework.permissions import SAFE_METHODS, BasePermission


def es_admin(usuario) -> bool:
    return bool(usuario and usuario.is_authenticated and (usuario.is_superuser or getattr(usuario, "es_admin", False)))


def operador_de(usuario):
    """Perfil de operador turístico del usuario, o None."""
    if not usuario or not usuario.is_authenticated:
        return None
    return getattr(usuario, "perfil_operador", None)


def tiene_permiso(usuario, permiso: str) -> bool:
    return bool(usuario and usuario.is_authenticated and usuario.tiene_permiso(permiso))


class PermisoPorRol(BasePermission):
    message = "No tiene permisos para realizar esta acción."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            permiso = getattr(view, "permiso_lectura", None)
            if permiso is None:
                return True
            if permiso == "autenticado":
                return bool(request.user and request.user.is_authenticated)
        else:
            permiso = getattr(view, "permiso_escritura", None)
            if permiso is None:
                return bool(request.user and request.user.is_authenticated)
        return tiene_permiso(request.user, permiso)

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS or es_admin(request.user):
            return True
        obtener_propietario = getattr(view, "propietario_de", None)
        if obtener_propietario is None:
            return True
        operador = operador_de(request.user)
        return operador is not None and obtener_propietario(obj) == operador


class EsAdministrador(BasePermission):
    message = "Solo el administrador puede realizar esta acción."

    def has_permission(self, request, view):
        return es_admin(request.user)
