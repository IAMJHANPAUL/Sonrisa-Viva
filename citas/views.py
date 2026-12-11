from datetime import date

from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from apps.core.permissions import TODOS, Rol, obtener_rol, puede, roles_permitidos

from .forms import CitaForm
from .models import Cita

GESTION = (Rol.RECEPCION,)


@roles_permitidos(*TODOS)
def lista(request):
    citas = Cita.objects.select_related("paciente", "odontologo", "servicio")
    if obtener_rol(request.user) == Rol.ODONTOLOGO:
        citas = citas.filter(odontologo=request.user)  # el odontólogo ve solo su agenda
    fecha = request.GET.get("fecha", "")
    estado = request.GET.get("estado", "")
    if fecha:
        try:
            citas = citas.filter(fecha_hora__date=date.fromisoformat(fecha))
        except ValueError:
            messages.error(request, "Fecha inválida.")
    else:
        citas = citas.filter(fecha_hora__date__gte=timezone.localdate())
    if estado:
        citas = citas.filter(estado=estado)
    pagina = Paginator(citas, 15).get_page(request.GET.get("page"))
    return render(request, "citas/lista.html", {
        "pagina": pagina, "fecha": fecha, "estado": estado, "estados": Cita.Estado.choices})


@roles_permitidos(*GESTION)
def crear(request):
    form = CitaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        cita = form.save(commit=False)
        cita.creada_por = request.user
        cita.save()
        messages.success(request, "Cita programada correctamente.")
        return redirect("citas:lista")
    return render(request, "pages/formulario.html", {
        "titulo": "Programar cita", "form": form, "cancelar_url": "citas:lista"})


@roles_permitidos(*GESTION)
def editar(request, pk):
    cita = get_object_or_404(Cita, pk=pk)
    form = CitaForm(request.POST or None, instance=cita)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Cita actualizada.")
        return redirect("citas:lista")
    return render(request, "pages/formulario.html", {
        "titulo": "Editar cita", "form": form, "cancelar_url": "citas:lista"})


@roles_permitidos(Rol.RECEPCION, Rol.ODONTOLOGO)
@require_POST
def cambiar_estado(request, pk):
    cita = get_object_or_404(Cita, pk=pk)
    if not puede(request.user, Rol.RECEPCION) and cita.odontologo != request.user:
        messages.error(request, "Solo puede actualizar las citas de su propia agenda.")
        return redirect("citas:lista")
    nuevo = request.POST.get("estado")
    if nuevo not in Cita.Estado.values:
        messages.error(request, "Estado no válido.")
    else:
        cita.estado = nuevo
        cita.save(update_fields=["estado"])
        messages.success(request, f"Cita marcada como «{cita.get_estado_display()}».")
    destino = request.POST.get("next", "")
    if destino and url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
        return redirect(destino)
    return redirect("citas:lista")
