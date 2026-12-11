"""API REST de la clínica (lectura para el personal; escritura según rol)."""
from django.db.models import ProtectedError
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response

from apps.citas.models import Cita
from apps.pacientes.models import Paciente
from apps.tratamientos.models import Servicio

from .permissions import Rol, obtener_rol, puede
from .serializers import CitaSerializer, PacienteSerializer, ServicioSerializer

SOLO_ADMIN = ()
RECEPCION = (Rol.RECEPCION,)


def _sin_permiso(request, roles_escritura):
    """Devuelve una respuesta 403 si el usuario no puede ejecutar el método, o None."""
    if request.method in SAFE_METHODS:
        permitido = obtener_rol(request.user) is not None
    else:
        permitido = puede(request.user, *roles_escritura)
    if permitido:
        return None
    return Response({"error": "No tiene permisos para esta operación."},
                    status=status.HTTP_403_FORBIDDEN)


def _lista(request, queryset, Serializer, roles_escritura):
    if (denegado := _sin_permiso(request, roles_escritura)):
        return denegado
    if request.method == "GET":
        return Response(Serializer(queryset, many=True).data)
    serializador = Serializer(data=request.data)
    serializador.is_valid(raise_exception=True)
    serializador.save()
    return Response(serializador.data, status=status.HTTP_201_CREATED)


def _detalle(request, pk, Modelo, Serializer, roles_escritura, nombre):
    if (denegado := _sin_permiso(request, roles_escritura)):
        return denegado
    try:
        objeto = Modelo.objects.get(pk=pk)
    except Modelo.DoesNotExist:
        return Response({"error": f"{nombre} no encontrado"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        return Response(Serializer(objeto).data)
    if request.method == "DELETE":
        try:
            objeto.delete()
        except ProtectedError:
            return Response({"error": "No se puede eliminar: tiene registros asociados."},
                            status=status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)
    serializador = Serializer(objeto, data=request.data, partial=request.method == "PATCH")
    serializador.is_valid(raise_exception=True)
    serializador.save()
    return Response(serializador.data)


# ---- Servicios (reemplaza al antiguo recurso "productos") ----
@api_view(["GET", "POST"])
def servicios_lista(request):
    return _lista(request, Servicio.objects.all(), ServicioSerializer, SOLO_ADMIN)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
def servicios_detalle(request, pk):
    return _detalle(request, pk, Servicio, ServicioSerializer, SOLO_ADMIN, "Servicio")


# ---- Pacientes ----
@api_view(["GET", "POST"])
def pacientes_lista(request):
    return _lista(request, Paciente.objects.all(), PacienteSerializer, RECEPCION)


@api_view(["GET", "PUT", "PATCH"])
def pacientes_detalle(request, pk):
    return _detalle(request, pk, Paciente, PacienteSerializer, RECEPCION, "Paciente")


# ---- Citas ----
@api_view(["GET", "POST"])
def citas_lista(request):
    consulta = Cita.objects.select_related("paciente", "servicio")
    return _lista(request, consulta, CitaSerializer, RECEPCION)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
def citas_detalle(request, pk):
    return _detalle(request, pk, Cita, CitaSerializer, RECEPCION, "Cita")
