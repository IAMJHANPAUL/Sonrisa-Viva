from django import forms
from django.utils import timezone

from apps.tratamientos.forms import OdontologoChoiceField, odontologos_activos
from apps.tratamientos.models import Servicio

from .models import Cita


class CitaForm(forms.ModelForm):
    odontologo = OdontologoChoiceField(queryset=odontologos_activos(), label="Odontólogo")

    class Meta:
        model = Cita
        fields = ["paciente", "odontologo", "servicio", "fecha_hora", "estado", "motivo"]
        widgets = {
            "fecha_hora": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fecha_hora"].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"]
        self.fields["paciente"].queryset = self.fields["paciente"].queryset.filter(activo=True)
        self.fields["servicio"].queryset = Servicio.objects.filter(activo=True)
        self.fields["odontologo"].queryset = odontologos_activos()

    def clean_fecha_hora(self):
        fecha = self.cleaned_data["fecha_hora"]
        es_nueva = not self.instance.pk
        if es_nueva and fecha < timezone.now():
            raise forms.ValidationError("No se puede programar una cita en el pasado.")
        if not (8 <= timezone.localtime(fecha).hour < 20):
            raise forms.ValidationError("El horario de atención es de 08:00 a 20:00.")
        return fecha
