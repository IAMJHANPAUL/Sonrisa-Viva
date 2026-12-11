from .permissions import Rol, obtener_rol


def rol_usuario(request):
    """Expone el rol del usuario a todas las plantillas."""
    rol = obtener_rol(request.user)
    return {
        "rol": rol,
        "rol_nombre": Rol(rol).label if rol else "",
        "es_admin": rol == Rol.ADMINISTRADOR,
        "es_odontologo": rol == Rol.ODONTOLOGO,
        "es_recepcion": rol == Rol.RECEPCION,
        "es_asistente": rol == Rol.ASISTENTE,
    }
