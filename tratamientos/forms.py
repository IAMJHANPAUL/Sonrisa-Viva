from datetime import date

from django import forms
from django.contrib.auth import get_user_model

from apps.core.models import PerfilUsuario

from .models import Seguimiento, Servicio, Tratamiento


def odontologos_activos():
    return get_user_model().objects.filter(
        is_active=True, perfil__rol=PerfilUsuario.Rol.ODONTOLOGO
    ).order_by("last_name", "first_name")


class OdontologoChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.get_full_name() or obj.username


class ServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = ["nombre", "descripcion", "duracion_min", "precio", "activo"]
        widgets = {"descripcion": forms.Textarea(attrs={"rows": 3})}

    def clean_precio(self):
        precio = self.cleaned_data["precio"]
        if precio <= 0:
            raise forms.ValidationError("El precio debe ser mayor que cero.")
        return precio

    def clean_duracion_min(self):
        duracion = self.cleaned_data["duracion_min"]
        if duracion < 10:
            raise forms.ValidationError("La duración mínima es de 10 minutos.")
        return duracion


class TratamientoForm(forms.ModelForm):
    odontologo = OdontologoChoiceField(queryset=odontologos_activos(), label="Odontólogo")

    class Meta:
        model = Tratamiento
        fields = [
            "paciente", "servicio", "odontologo", "diagnostico",
            "sesiones_previstas", "estado", "fecha_inicio", "fecha_fin",
        ]
        widgets = {
            "fecha_inicio": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "fecha_fin": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "diagnostico": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["paciente"].queryset = self.fields["paciente"].queryset.filter(activo=True)
        self.fields["servicio"].queryset = Servicio.objects.filter(activo=True)
        self.fields["odontologo"].queryset = odontologos_activos()
        if not self.instance.pk:
            self.fields["fecha_inicio"].initial = date.today()

    def clean(self):
        datos = super().clean()
        inicio, fin = datos.get("fecha_inicio"), datos.get("fecha_fin")
        if inicio and fin and fin < inicio:
            self.add_error("fecha_fin", "La fecha de fin no puede ser anterior al inicio.")
        if datos.get("sesiones_previstas") == 0:
            self.add_error("sesiones_previstas", "Debe prever al menos una sesión.")
        return datos


class SeguimientoForm(forms.ModelForm):
    class Meta:
        model = Seguimiento
        fields = ["fecha", "descripcion"]
        widgets = {
            "fecha": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "descripcion": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fecha"].initial = date.today()

    def clean_fecha(self):
        fecha = self.cleaned_data["fecha"]
        if fecha > date.today():
            raise forms.ValidationError("No se puede registrar una atención con fecha futura.")
        return fecha
