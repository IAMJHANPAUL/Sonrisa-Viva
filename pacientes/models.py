from datetime import date

from django.core.validators import RegexValidator
from django.db import models


class Paciente(models.Model):
    dni = models.CharField(
        "DNI",
        max_length=8,
        unique=True,
        validators=[RegexValidator(r"^\d{8}$", "El DNI debe tener 8 dígitos.")],
    )
    nombres = models.CharField(max_length=80)
    apellidos = models.CharField(max_length=80)
    fecha_nacimiento = models.DateField("fecha de nacimiento")
    telefono = models.CharField("teléfono", max_length=20)
    email = models.EmailField("correo electrónico", blank=True)
    direccion = models.CharField("dirección", max_length=150, blank=True)
    alergias = models.TextField(blank=True, help_text="Alergias o reacciones conocidas.")
    antecedentes = models.TextField(
        blank=True, help_text="Antecedentes médicos u odontológicos relevantes."
    )
    activo = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["apellidos", "nombres"]

    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

    @property
    def edad(self):
        hoy = date.today()
        n = self.fecha_nacimiento
        return hoy.year - n.year - ((hoy.month, hoy.day) < (n.month, n.day))
