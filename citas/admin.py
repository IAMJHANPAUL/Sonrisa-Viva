from django.contrib import admin

from .models import Cita


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("fecha_hora", "paciente", "odontologo", "servicio", "estado")
    list_filter = ("estado", "odontologo", "servicio")
    date_hierarchy = "fecha_hora"
