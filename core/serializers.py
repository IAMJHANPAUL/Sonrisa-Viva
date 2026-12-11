from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from apps.citas.models import Cita
from apps.pacientes.models import Paciente
from apps.tratamientos.models import Servicio


class ServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Servicio
        fields = ["id", "nombre", "descripcion", "duracion_min", "precio", "activo"]

    def validate_precio(self, valor):
        if valor <= 0:
            raise serializers.ValidationError("El precio debe ser mayor que cero.")
        return valor


class PacienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Paciente
        fields = ["id", "dni", "nombres", "apellidos", "fecha_nacimiento", "telefono",
                  "email", "direccion", "alergias", "antecedentes", "activo"]


class CitaSerializer(serializers.ModelSerializer):
    paciente_nombre = serializers.CharField(source="paciente.nombre_completo", read_only=True)
    servicio_nombre = serializers.CharField(source="servicio.nombre", read_only=True)

    class Meta:
        model = Cita
        fields = ["id", "paciente", "paciente_nombre", "odontologo", "servicio",
                  "servicio_nombre", "fecha_hora", "estado", "motivo"]

    def validate(self, datos):
        """Reutiliza la validación del modelo (no permitir citas superpuestas)."""
        instancia = Cita(**{k: v for k, v in datos.items()})
        if self.instance:
            instancia.pk = self.instance.pk
            for campo in ("paciente", "odontologo", "servicio", "fecha_hora", "estado"):
                if campo not in datos:
                    setattr(instancia, campo, getattr(self.instance, campo))
        try:
            instancia.clean()
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages)
        return datos
