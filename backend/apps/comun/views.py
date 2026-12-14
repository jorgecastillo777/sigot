from django.http import JsonResponse


def inicio(request):
    """Página raíz de la API: indica dónde está la documentación."""
    return JsonResponse(
        {
            "servicio": "SIGOT API - Sistema Integral de Gestión para Operadores Turísticos",
            "documentacion": "/api/docs/",
            "api": "/api/v1/",
            "estado": "/api/health/",
            "administracion": "/admin/",
        }
    )


def no_encontrado(request, exception=None):
    return JsonResponse({"detail": "Recurso no encontrado.", "errores": None}, status=404)


def error_servidor(request):
    return JsonResponse(
        {"detail": "Ocurrió un error interno. Intente de nuevo más tarde.", "errores": None}, status=500
    )
