from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("cuentas/", include("django.contrib.auth.urls")),
    path("pacientes/", include("apps.pacientes.urls")),
    path("citas/", include("apps.citas.urls")),
    path("tratamientos/", include("apps.tratamientos.urls")),
    path("", include("apps.core.urls")),
]
