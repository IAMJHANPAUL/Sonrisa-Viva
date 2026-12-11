from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Cita(models.Model):
    class Estado(models.TextChoices):
        PROGRAMADA = "PROG", "Programada"
        CONFIRMADA = "CONF", "Confirmada"
        ATENDIDA = "ATEN", "Atendida"
        CANCELADA = "CANC", "Cancelada"
        NO_ASISTIO = "NOAS", "No asistió"

    ESTADOS_ACTIVOS = (Estado.PROGRAMADA, Estado.CONFIRMADA)

    paciente = models.ForeignKey(
        "pacientes.Paciente", on_delete=models.PROTECT, related_name="citas"
    )
    odontologo = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="citas",
        verbose_name="odontólogo",
    )
    servicio = models.ForeignKey(
        "tratamientos.Servicio", on_delete=models.PROTECT, related_name="citas"
    )
    fecha_hora = models.DateTimeField("fecha y hora")
    estado = models.CharField(max_length=4, choices=Estado.choices, default=Estado.PROGRAMADA)
    motivo = models.CharField(max_length=200, blank=True)
    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="citas_registradas",
    )
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["fecha_hora"]

    def __str__(self):
        return f"{self.paciente} – {self.fecha_hora:%d/%m/%Y %H:%M}"

    @property
    def fecha_fin(self):
        return self.fecha_hora + timedelta(minutes=self.servicio.duracion_min)

    def clean(self):
        """Evita que un odontólogo tenga dos citas activas superpuestas."""
        super().clean()
        if not (self.fecha_hora and self.odontologo_id and self.servicio_id):
            return
        if self.estado not in self.ESTADOS_ACTIVOS:
            return
        inicio, fin = self.fecha_hora, self.fecha_fin
        posibles = (
            Cita.objects.filter(
                odontologo_id=self.odontologo_id,
                estado__in=self.ESTADOS_ACTIVOS,
                fecha_hora__lt=fin,
                fecha_hora__gte=inicio - timedelta(hours=8),
            )
            .exclude(pk=self.pk)
            .select_related("servicio")
        )
        for otra in posibles:
            if otra.fecha_fin > inicio:
                raise ValidationError(
                    "El odontólogo ya tiene una cita en ese horario "
                    f"({otra.fecha_hora:%H:%M} – {otra.fecha_fin:%H:%M})."
                )
