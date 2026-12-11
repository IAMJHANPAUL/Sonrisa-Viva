from django.urls import path

from . import views

app_name = "tratamientos"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("nuevo/", views.crear, name="crear"),
    path("<int:pk>/", views.detalle, name="detalle"),
    path("<int:pk>/editar/", views.editar, name="editar"),
    path("<int:pk>/seguimiento/", views.seguimiento_crear, name="seguimiento_crear"),
    path("servicios/", views.servicios, name="servicios"),
    path("servicios/nuevo/", views.servicio_crear, name="servicio_crear"),
    path("servicios/<int:pk>/editar/", views.servicio_editar, name="servicio_editar"),
    path("servicios/<int:pk>/eliminar/", views.servicio_eliminar, name="servicio_eliminar"),
]
