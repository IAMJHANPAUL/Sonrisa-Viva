"""Control de acceso por roles del personal de la clínica."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import PerfilUsuario

Rol = PerfilUsuario.Rol


def obtener_rol(user):
    """Devuelve el código de rol del usuario o None si no tiene rol asignado."""
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return Rol.ADMINISTRADOR
    perfil = getattr(user, "perfil", None)
    return perfil.rol if perfil else None


def puede(user, *roles):
    """True si el usuario es administrador o tiene alguno de los roles indicados."""
    rol = obtener_rol(user)
    return rol == Rol.ADMINISTRADOR or rol in roles


def roles_permitidos(*roles):
    """Decorador: exige sesión iniciada y alguno de los roles indicados (el administrador siempre accede)."""

    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if not puede(request.user, *roles):
                raise PermissionDenied
            return vista(request, *args, **kwargs)

        return login_required(envoltura)

    return decorador


TODOS = (Rol.ODONTOLOGO, Rol.RECEPCION, Rol.ASISTENTE)
