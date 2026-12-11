from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.core.permissions import TODOS, Rol, roles_permitidos

from .forms import SeguimientoForm, ServicioForm, TratamientoForm
from .models import Servicio, Tratamiento

CLINICO = (Rol.ODONTOLOGO,)
REGISTRA_SEGUIMIENTO = (Rol.ODONTOLOGO, Rol.ASISTENTE)


# ---------- Servicios (catálogo) ----------
@roles_permitidos(*TODOS)
def servicios(request):
    return render(request, "tratamientos/servicios.html", {"servicios": Servicio.objects.all()})


@roles_permitidos()
def servicio_crear(request):
    form = ServicioForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Servicio creado.")
        return redirect("tratamientos:servicios")
    return render(request, "pages/formulario.html", {
        "titulo": "Nuevo servicio", "form": form, "cancelar_url": "tratamientos:servicios"})


@roles_permitidos()
def servicio_editar(request, pk):
    servicio = get_object_or_404(Servicio, pk=pk)
    form = ServicioForm(request.POST or None, instance=servicio)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Servicio actualizado.")
        return redirect("tratamientos:servicios")
    return render(request, "pages/formulario.html", {
        "titulo": f"Editar servicio: {servicio.nombre}", "form": form,
        "cancelar_url": "tratamientos:servicios"})


@roles_permitidos()
@require_POST
def servicio_eliminar(request, pk):
    servicio = get_object_or_404(Servicio, pk=pk)
    try:
        servicio.delete()
        messages.success(request, "Servicio eliminado.")
    except ProtectedError:
        messages.error(request, "No se puede eliminar: el servicio tiene citas o tratamientos asociados. Desactívelo.")
    return redirect("tratamientos:servicios")


# ---------- Tratamientos ----------
@roles_permitidos(*TODOS)
def lista(request):
    tratamientos = Tratamiento.objects.select_related("paciente", "servicio", "odontologo")
    estado = request.GET.get("estado", "")
    if estado:
        tratamientos = tratamientos.filter(estado=estado)
    return render(request, "tratamientos/lista.html", {
        "tratamientos": tratamientos, "estado": estado, "estados": Tratamiento.Estado.choices})


@roles_permitidos(*CLINICO)
def crear(request):
    form = TratamientoForm(request.POST or None, initial={"odontologo": request.user.pk})
    if request.method == "POST" and form.is_valid():
        tratamiento = form.save()
        messages.success(request, "Tratamiento registrado.")
        return redirect("tratamientos:detalle", pk=tratamiento.pk)
    return render(request, "pages/formulario.html", {
        "titulo": "Nuevo tratamiento", "form": form, "cancelar_url": "tratamientos:lista"})


@roles_permitidos(*TODOS)
def detalle(request, pk):
    tratamiento = get_object_or_404(
        Tratamiento.objects.select_related("paciente", "servicio", "odontologo"), pk=pk)
    form = SeguimientoForm()
    return render(request, "tratamientos/detalle.html", {
        "tratamiento": tratamiento, "form": form,
        "seguimientos": tratamiento.seguimientos.select_related("registrado_por")})


@roles_permitidos(*CLINICO)
def editar(request, pk):
    tratamiento = get_object_or_404(Tratamiento, pk=pk)
    form = TratamientoForm(request.POST or None, instance=tratamiento)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Tratamiento actualizado.")
        return redirect("tratamientos:detalle", pk=pk)
    return render(request, "pages/formulario.html", {
        "titulo": "Editar tratamiento", "form": form, "cancelar_url": "tratamientos:lista"})


@roles_permitidos(*REGISTRA_SEGUIMIENTO)
@require_POST
def seguimiento_crear(request, pk):
    tratamiento = get_object_or_404(Tratamiento, pk=pk)
    form = SeguimientoForm(request.POST)
    if form.is_valid():
        seguimiento = form.save(commit=False)
        seguimiento.tratamiento = tratamiento
        seguimiento.registrado_por = request.user
        seguimiento.save()
        messages.success(request, "Seguimiento registrado.")
    else:
        messages.error(request, "No se pudo registrar: " + "; ".join(
            e for errores in form.errors.values() for e in errores))
    return redirect("tratamientos:detalle", pk=pk)
