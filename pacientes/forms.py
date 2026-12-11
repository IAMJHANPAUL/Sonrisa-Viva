from django import forms

from .models import Paciente


class PacienteForm(forms.ModelForm):
    class Meta:
        model = Paciente
        fields = [
            "dni", "nombres", "apellidos", "fecha_nacimiento", "telefono",
            "email", "direccion", "alergias", "antecedentes",
        ]
        widgets = {
            "fecha_nacimiento": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "alergias": forms.Textarea(attrs={"rows": 2}),
            "antecedentes": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_fecha_nacimiento(self):
        from datetime import date

        fecha = self.cleaned_data["fecha_nacimiento"]
        if fecha > date.today():
            raise forms.ValidationError("La fecha de nacimiento no puede ser futura.")
        return fecha
