from django.conf import settings
from django.db import models


class Servicio(models.Model):
    """Catálogo de servicios odontológicos que ofrece la clínica."""

    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField("descripción", blank=True)
    duracion_min = models.PositiveSmallIntegerField("duración (min)", default=30)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Tratamiento(models.Model):
    class Estado(models.TextChoices):
        EN_CURSO = "CURSO", "En curso"
        FINALIZADO = "FIN", "Finalizado"
        SUSPENDIDO = "SUSP", "Suspendido"

    paciente = models.ForeignKey(
        "pacientes.Paciente", on_delete=models.PROTECT, related_name="tratamientos"
    )
    servicio = models.ForeignKey(Servicio, on_delete=models.PROTECT, related_name="tratamientos")
    odontologo = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="tratamientos",
        verbose_name="odontólogo",
    )
    diagnostico = models.TextField("diagnóstico")
    sesiones_previstas = models.PositiveSmallIntegerField("sesiones previstas", default=1)
    estado = models.CharField(max_length=5, choices=Estado.choices, default=Estado.EN_CURSO)
    fecha_inicio = models.DateField("fecha de inicio")
    fecha_fin = models.DateField("fecha de fin", null=True, blank=True)

    class Meta:
        ordering = ["-fecha_inicio", "-id"]

    def __str__(self):
        return f"{self.servicio} – {self.paciente}"

    @property
    def avance(self):
        """Porcentaje de avance según los seguimientos registrados."""
        if not self.sesiones_previstas:
            return 0
        return min(100, round(self.seguimientos.count() * 100 / self.sesiones_previstas))


class Seguimiento(models.Model):
    """Registro de cada atención o evolución de un tratamiento."""

    tratamiento = models.ForeignKey(
        Tratamiento, on_delete=models.CASCADE, related_name="seguimientos"
    )
    fecha = models.DateField()
    descripcion = models.TextField("descripción de la atención")
    registrado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="seguimientos"
    )

    class Meta:
        ordering = ["-fecha", "-id"]

    def __str__(self):
        return f"Seguimiento {self.fecha} – {self.tratamiento}"
