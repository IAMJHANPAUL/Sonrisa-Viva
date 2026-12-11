from datetime import date

from django.db.models import Count
from django.db.models.functions import ExtractHour
from django.shortcuts import render
from django.utils import timezone

from apps.citas.models import Cita
from apps.pacientes.models import Paciente
from apps.tratamientos.models import Servicio, Tratamiento

from .permissions import Rol, obtener_rol, roles_permitidos


def home(request):
    """Página pública para visitantes y panel de control para el personal."""
    contexto = {
        "nombre_negocio": "Clínica Dental Sonrisa Viva",
        "mensaje": "Cuidamos tu sonrisa con atención profesional y cercana.",
        "servicios": Servicio.objects.filter(activo=True),
    }
    rol = obtener_rol(request.user)
    if rol:
        hoy = timezone.localdate()
        citas_hoy = Cita.objects.filter(fecha_hora__date=hoy).select_related(
            "paciente", "odontologo", "servicio")
        if rol == Rol.ODONTOLOGO:
            citas_hoy = citas_hoy.filter(odontologo=request.user)
        contexto.update({
            "citas_hoy": citas_hoy,
            "total_pacientes": Paciente.objects.filter(activo=True).count(),
            "citas_pendientes": Cita.objects.filter(
                estado__in=Cita.ESTADOS_ACTIVOS, fecha_hora__date__gte=hoy).count(),
            "tratamientos_en_curso": Tratamiento.objects.filter(
                estado=Tratamiento.Estado.EN_CURSO).count(),
        })
    return render(request, "pages/home.html", contexto)


def _con_porcentaje(filas, clave="total"):
    """Agrega el porcentaje relativo al mayor valor (para dibujar barras simples)."""
    filas = list(filas)
    maximo = max((f[clave] for f in filas), default=0) or 1
    for f in filas:
        f["pct"] = round(f[clave] * 100 / maximo)
    return filas


@roles_permitidos()
def reportes(request):
    """Reportes básicos para apoyar decisiones de horarios, tratamientos y servicios."""
    citas = Cita.objects.all()
    desde, hasta = request.GET.get("desde", ""), request.GET.get("hasta", "")
    try:
        if desde:
            citas = citas.filter(fecha_hora__date__gte=date.fromisoformat(desde))
        if hasta:
            citas = citas.filter(fecha_hora__date__lte=date.fromisoformat(hasta))
    except ValueError:
        desde = hasta = ""
        citas = Cita.objects.all()

    por_estado = [
        {"nombre": etiqueta, "total": citas.filter(estado=codigo).count()}
        for codigo, etiqueta in Cita.Estado.choices
    ]
    por_odontologo = citas.values("odontologo__first_name", "odontologo__last_name",
                                  "odontologo__username").annotate(
        total=Count("id")).order_by("-total")
    por_servicio = citas.values("servicio__nombre").annotate(total=Count("id")).order_by("-total")[:5]
    por_hora = citas.annotate(hora=ExtractHour("fecha_hora")).values("hora").annotate(
        total=Count("id")).order_by("hora")
    trat_servicio = Tratamiento.objects.values("servicio__nombre").annotate(
        total=Count("id")).order_by("-total")[:5]
    trat_estado = [
        {"nombre": etiqueta, "total": Tratamiento.objects.filter(estado=codigo).count()}
        for codigo, etiqueta in Tratamiento.Estado.choices
    ]
    total = citas.count()
    atendidas = citas.filter(estado=Cita.Estado.ATENDIDA).count()
    inasistencias = citas.filter(estado=Cita.Estado.NO_ASISTIO).count()

    return render(request, "pages/reportes.html", {
        "desde": desde, "hasta": hasta, "total_citas": total,
        "atendidas": atendidas, "inasistencias": inasistencias,
        "tasa_atencion": round(atendidas * 100 / total) if total else 0,
        "por_estado": _con_porcentaje(por_estado),
        "por_odontologo": _con_porcentaje(por_odontologo),
        "por_servicio": _con_porcentaje(por_servicio),
        "por_hora": _con_porcentaje(por_hora),
        "trat_servicio": _con_porcentaje(trat_servicio),
        "trat_estado": _con_porcentaje(trat_estado),
    })
