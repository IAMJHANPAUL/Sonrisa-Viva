from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.core.permissions import TODOS, Rol, roles_permitidos

from .forms import PacienteForm
from .models import Paciente

GESTION = (Rol.RECEPCION,)


@roles_permitidos(*TODOS)
def lista(request):
    q = request.GET.get("q", "").strip()
    pacientes = Paciente.objects.all()
    if q:
        pacientes = pacientes.filter(
            Q(dni__icontains=q) | Q(nombres__icontains=q) | Q(apellidos__icontains=q)
        )
    if request.GET.get("estado") == "inactivos":
        pacientes = pacientes.filter(activo=False)
    else:
        pacientes = pacientes.filter(activo=True)
    pagina = Paginator(pacientes, 10).get_page(request.GET.get("page"))
    return render(request, "pacientes/lista.html", {"pagina": pagina, "q": q})


@roles_permitidos(*TODOS)
def detalle(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    contexto = {
        "paciente": paciente,
        "citas": paciente.citas.select_related("odontologo", "servicio")[:10],
        "tratamientos": paciente.tratamientos.select_related("servicio", "odontologo"),
    }
    return render(request, "pacientes/detalle.html", contexto)


@roles_permitidos(*GESTION)
def crear(request):
    form = PacienteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        paciente = form.save()
        messages.success(request, "Paciente registrado correctamente.")
        return redirect("pacientes:detalle", pk=paciente.pk)
    return render(request, "pages/formulario.html", {
        "titulo": "Registrar paciente", "form": form,
        "cancelar_url": "pacientes:lista",
    })


@roles_permitidos(*GESTION)
def editar(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    form = PacienteForm(request.POST or None, instance=paciente)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Datos del paciente actualizados.")
        return redirect("pacientes:detalle", pk=paciente.pk)
    return render(request, "pages/formulario.html", {
        "titulo": f"Editar paciente: {paciente.nombre_completo}", "form": form,
        "cancelar_url": "pacientes:lista",
    })


@roles_permitidos(*GESTION)
@require_POST
def cambiar_estado(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    paciente.activo = not paciente.activo
    paciente.save(update_fields=["activo"])
    estado = "activado" if paciente.activo else "desactivado"
    messages.success(request, f"Paciente {estado}.")
    return redirect("pacientes:detalle", pk=pk)
