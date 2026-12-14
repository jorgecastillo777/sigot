from django.urls import path

from .views import DashboardView, HistorialReportesView, ReporteView

urlpatterns = [
    path("reportes/dashboard/", DashboardView.as_view(), name="reporte-dashboard"),
    path("reportes/historial/", HistorialReportesView.as_view(), name="reporte-historial"),
    path("reportes/<slug:tipo>/", ReporteView.as_view(), name="reporte"),
]
