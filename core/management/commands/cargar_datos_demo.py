"""Carga datos de demostración: usuarios por rol, servicios, pacientes, citas y tratamientos."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.citas.models import Cita
from apps.core.models import PerfilUsuario
from apps.pacientes.models import Paciente
from apps.tratamientos.models import Seguimiento, Servicio, Tratamiento

CLAVE_DEMO = "Sonrisa2026!"
Rol = PerfilUsuario.Rol

USUARIOS = [
    ("admin", "Marcela", "Rojas", Rol.ADMINISTRADOR, "", True),
    ("dr.paredes", "Luis", "Paredes", Rol.ODONTOLOGO, "Ortodoncia", False),
    ("dra.quispe", "Ana", "Quispe", Rol.ODONTOLOGO, "Endodoncia", False),
    ("recepcion", "Carla", "Mendoza", Rol.RECEPCION, "", False),
    ("asistente", "Jorge", "Salas", Rol.ASISTENTE, "", False),
]

SERVICIOS = [
    ("Consulta y diagnóstico", "Evaluación general y plan de tratamiento.", 30, 60),
    ("Limpieza dental", "Profilaxis y eliminación de sarro.", 45, 90),
    ("Obturación (empaste)", "Restauración de piezas con caries.", 45, 120),
    ("Endodoncia", "Tratamiento de conducto.", 60, 450),
    ("Ortodoncia (control)", "Control mensual de brackets.", 30, 150),
    ("Extracción simple", "Extracción de pieza dental.", 40, 130),
    ("Blanqueamiento dental", "Aclaramiento dental en consultorio.", 60, 380),
    ("Profilaxis infantil", "Limpieza y flúor para niños.", 30, 80),
]

PACIENTES = [
    ("70123456", "Rosa", "Huamán Flores", "1988-03-14", "987654321"),
    ("71234567", "Diego", "Castillo Ramos", "1995-07-22", "987111222"),
    ("45678901", "Lucía", "Vargas Soto", "1979-11-05", "986333444"),
    ("72345678", "Mateo", "Rivera Núñez", "2015-01-30", "985222111"),
    ("43219876", "Elena", "Torres Díaz", "1966-09-18", "984555666"),
    ("74561230", "Sebastián", "Aguilar Peña", "2001-05-09", "983777888"),
    ("40987654", "Carmen", "Salazar Ortiz", "1958-12-25", "982999000"),
    ("75432109", "Valeria", "Cruz Medina", "1999-02-11", "981123456"),
]


class Command(BaseCommand):
    help = "Carga datos de demostración para la Clínica Dental Sonrisa Viva."

    def handle(self, *args, **opciones):
        User = get_user_model()
        usuarios = {}
        for username, nombre, apellido, rol, especialidad, super_ in USUARIOS:
            user, creado = User.objects.get_or_create(username=username, defaults={
                "first_name": nombre, "last_name": apellido,
                "email": f"{username}@sonrisaviva.pe", "is_staff": super_, "is_superuser": super_})
            if creado:
                user.set_password(CLAVE_DEMO)
                user.save()
            PerfilUsuario.objects.get_or_create(user=user, defaults={
                "rol": rol, "especialidad": especialidad})
            usuarios[username] = user

        servicios = [Servicio.objects.get_or_create(nombre=n, defaults={
            "descripcion": d, "duracion_min": m, "precio": p})[0] for n, d, m, p in SERVICIOS]
        pacientes = [Paciente.objects.get_or_create(dni=dni, defaults={
            "nombres": n, "apellidos": a, "fecha_nacimiento": f, "telefono": t,
            "email": f"{n.lower()}@correo.pe"})[0] for dni, n, a, f, t in PACIENTES]

        if not Cita.objects.exists():
            ahora = timezone.localtime().replace(minute=0, second=0, microsecond=0)
            base = ahora.replace(hour=9) + timedelta(days=1)
            odontologos = [usuarios["dr.paredes"], usuarios["dra.quispe"]]
            for i, paciente in enumerate(pacientes):
                Cita.objects.create(
                    paciente=paciente, odontologo=odontologos[i % 2],
                    servicio=servicios[i % len(servicios)],
                    fecha_hora=base + timedelta(days=i // 2, hours=(i % 2) * 2 + i % 3),
                    estado=Cita.Estado.CONFIRMADA if i % 2 else Cita.Estado.PROGRAMADA,
                    motivo="Control programado", creada_por=usuarios["recepcion"])
            # Historial de citas pasadas (para los reportes)
            for i in range(10):
                Cita.objects.create(
                    paciente=pacientes[i % len(pacientes)], odontologo=odontologos[i % 2],
                    servicio=servicios[(i * 3) % len(servicios)],
                    fecha_hora=base - timedelta(days=3 + i, hours=-(i % 5)),
                    estado=Cita.Estado.ATENDIDA if i % 4 else Cita.Estado.NO_ASISTIO,
                    creada_por=usuarios["recepcion"])

        if not Tratamiento.objects.exists():
            hoy = timezone.localdate()
            for i, (paciente, servicio_idx, sesiones) in enumerate(
                    [(pacientes[0], 4, 12), (pacientes[2], 3, 3), (pacientes[5], 6, 2)]):
                t = Tratamiento.objects.create(
                    paciente=paciente, servicio=servicios[servicio_idx],
                    odontologo=usuarios["dr.paredes" if i != 1 else "dra.quispe"],
                    diagnostico="Diagnóstico inicial registrado en la primera consulta.",
                    sesiones_previstas=sesiones, fecha_inicio=hoy - timedelta(days=30 * (i + 1)))
                for j in range(i + 1):
                    Seguimiento.objects.create(
                        tratamiento=t, fecha=t.fecha_inicio + timedelta(days=7 * j),
                        descripcion="Sesión realizada sin complicaciones.",
                        registrado_por=usuarios["asistente"])

        self.stdout.write(self.style.SUCCESS(
            f"Datos de demostración cargados. Contraseña de todos los usuarios: {CLAVE_DEMO}"))
