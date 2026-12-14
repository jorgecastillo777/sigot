from django.db import connection
from django.http import JsonResponse


class HealthCheckMiddleware:
    """
    Responde /api/health/ antes de validar ALLOWED_HOSTS y antes de redirigir a HTTPS,
    para que el health check interno de Render funcione siempre.
    """

    RUTA = "/api/health/"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path != self.RUTA:
            return self.get_response(request)
        try:
            connection.ensure_connection()
            base_datos, estado = "ok", 200
        except Exception:  # noqa: BLE001 - cualquier fallo de conexión es un estado no saludable
            base_datos, estado = "error", 503
        return JsonResponse(
            {"status": "ok" if estado == 200 else "error", "database": base_datos, "service": "SIGOT API"},
            status=estado,
        )
