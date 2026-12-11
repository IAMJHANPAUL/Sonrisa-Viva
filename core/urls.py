from django.urls import path

from . import api_views, views

urlpatterns = [
    path("", views.home, name="home"),
    path("reportes/", views.reportes, name="reportes"),
    # API REST
    path("api/servicios/", api_views.servicios_lista, name="api_servicios"),
    path("api/servicios/<int:pk>/", api_views.servicios_detalle, name="api_detalle_servicio"),
    path("api/pacientes/", api_views.pacientes_lista, name="api_pacientes"),
    path("api/pacientes/<int:pk>/", api_views.pacientes_detalle, name="api_detalle_paciente"),
    path("api/citas/", api_views.citas_lista, name="api_citas"),
    path("api/citas/<int:pk>/", api_views.citas_detalle, name="api_detalle_cita"),
]
