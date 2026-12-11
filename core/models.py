from django.conf import settings
from django.db import models


class PerfilUsuario(models.Model):
    """Perfil que asigna un rol del personal de la clínica a un usuario."""

    class Rol(models.TextChoices):
        ADMINISTRADOR = "ADMIN", "Administrador"
        ODONTOLOGO = "ODONT", "Odontólogo"
        RECEPCION = "RECEP", "Recepcionista"
        ASISTENTE = "ASIST", "Asistente"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil"
    )
    rol = models.CharField(max_length=5, choices=Rol.choices, default=Rol.RECEPCION)
    telefono = models.CharField(max_length=20, blank=True)
    especialidad = models.CharField(
        max_length=80, blank=True, help_text="Solo para odontólogos."
    )
    colegiatura = models.CharField(
        "N.º de colegiatura", max_length=20, blank=True, help_text="Solo para odontólogos."
    )

    class Meta:
        verbose_name = "perfil de usuario"
        verbose_name_plural = "perfiles de usuario"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.get_rol_display()})"
