from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import PerfilUsuario


class PerfilInline(admin.StackedInline):
    model = PerfilUsuario
    can_delete = False


class UsuarioAdmin(UserAdmin):
    inlines = [PerfilInline]
    list_display = ("username", "first_name", "last_name", "email", "is_active", "rol")

    @admin.display(description="Rol")
    def rol(self, obj):
        return obj.perfil.get_rol_display() if hasattr(obj, "perfil") else "—"


admin.site.unregister(User)
admin.site.register(User, UsuarioAdmin)
