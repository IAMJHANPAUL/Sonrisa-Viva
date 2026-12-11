from django.contrib import admin

from .models import Seguimiento, Servicio, Tratamiento


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ("nombre", "duracion_min", "precio", "activo")
    list_filter = ("activo",)
    search_fields = ("nombre",)


class SeguimientoInline(admin.TabularInline):
    model = Seguimiento
    extra = 0


@admin.register(Tratamiento)
class TratamientoAdmin(admin.ModelAdmin):
    list_display = ("paciente", "servicio", "odontologo", "estado", "fecha_inicio")
    list_filter = ("estado", "servicio")
    inlines = [SeguimientoInline]
