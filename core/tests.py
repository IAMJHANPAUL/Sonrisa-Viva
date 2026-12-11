from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.citas.models import Cita
from apps.core.models import PerfilUsuario
from apps.pacientes.models import Paciente
from apps.tratamientos.models import Servicio, Tratamiento

User = get_user_model()
Rol = PerfilUsuario.Rol


def crear_usuario(username, rol, **extra):
    user = User.objects.create_user(username, password="clave12345", **extra)
    PerfilUsuario.objects.create(user=user, rol=rol)
    return user


class BaseTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = crear_usuario("admin1", Rol.ADMINISTRADOR)
        cls.odonto = crear_usuario("odonto1", Rol.ODONTOLOGO, first_name="Luis", last_name="Paredes")
        cls.odonto2 = crear_usuario("odonto2", Rol.ODONTOLOGO)
        cls.recep = crear_usuario("recep1", Rol.RECEPCION)
        cls.asist = crear_usuario("asist1", Rol.ASISTENTE)
        cls.servicio = Servicio.objects.create(nombre="Limpieza", duracion_min=60, precio=90)
        cls.paciente = Paciente.objects.create(
            dni="12345678", nombres="Ana", apellidos="Pérez", fecha_nacimiento="1990-05-01",
            telefono="999888777")

    def manana(self, hora=10):
        base = timezone.localtime() + timedelta(days=1)
        return base.replace(hour=hora, minute=0, second=0, microsecond=0)

    def crear_cita(self, hora=10, odontologo=None, estado=Cita.Estado.PROGRAMADA):
        return Cita.objects.create(
            paciente=self.paciente, odontologo=odontologo or self.odonto, servicio=self.servicio,
            fecha_hora=self.manana(hora), estado=estado)


class AutenticacionYRolesTests(BaseTest):
    def test_login_correcto(self):
        r = self.client.post(reverse("login"), {"username": "recep1", "password": "clave12345"})
        self.assertRedirects(r, reverse("home"))

    def test_login_contrasena_incorrecta(self):
        r = self.client.post(reverse("login"), {"username": "recep1", "password": "mala"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "incorrectos")

    def test_pagina_restringida_exige_login(self):
        r = self.client.get(reverse("pacientes:lista"))
        self.assertRedirects(r, f"{reverse('login')}?next={reverse('pacientes:lista')}")

    def test_home_publica_visible_sin_sesion(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)

    def test_reportes_solo_administrador(self):
        self.client.force_login(self.recep)
        self.assertEqual(self.client.get(reverse("reportes")).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("reportes")).status_code, 200)

    def test_asistente_no_puede_crear_pacientes(self):
        self.client.force_login(self.asist)
        self.assertEqual(self.client.get(reverse("pacientes:crear")).status_code, 403)

    def test_odontologo_no_gestiona_servicios(self):
        self.client.force_login(self.odonto)
        self.assertEqual(self.client.get(reverse("tratamientos:servicio_crear")).status_code, 403)

    def test_usuario_sin_perfil_no_accede(self):
        sin_rol = User.objects.create_user("sinrol", password="clave12345")
        self.client.force_login(sin_rol)
        self.assertEqual(self.client.get(reverse("pacientes:lista")).status_code, 403)


class PacientesTests(BaseTest):
    def test_recepcion_registra_paciente(self):
        self.client.force_login(self.recep)
        r = self.client.post(reverse("pacientes:crear"), {
            "dni": "87654321", "nombres": "Juan", "apellidos": "Soto",
            "fecha_nacimiento": "1985-01-10", "telefono": "900111222"})
        self.assertEqual(Paciente.objects.filter(dni="87654321").count(), 1)
        self.assertEqual(r.status_code, 302)

    def test_dni_invalido_y_duplicado(self):
        self.client.force_login(self.recep)
        datos = {"nombres": "X", "apellidos": "Y", "fecha_nacimiento": "1985-01-10", "telefono": "1"}
        r = self.client.post(reverse("pacientes:crear"), {**datos, "dni": "123"})
        self.assertContains(r, "8 dígitos")
        r = self.client.post(reverse("pacientes:crear"), {**datos, "dni": "12345678"})
        self.assertEqual(Paciente.objects.count(), 1)

    def test_busqueda(self):
        self.client.force_login(self.recep)
        r = self.client.get(reverse("pacientes:lista"), {"q": "Pérez"})
        self.assertContains(r, "Pérez, Ana")
        r = self.client.get(reverse("pacientes:lista"), {"q": "zzz"})
        self.assertContains(r, "No se encontraron")

    def test_edad(self):
        p = Paciente(fecha_nacimiento=date.today().replace(year=date.today().year - 30))
        self.assertEqual(p.edad, 30)


class CitasTests(BaseTest):
    def test_crear_cita(self):
        self.client.force_login(self.recep)
        r = self.client.post(reverse("citas:crear"), {
            "paciente": self.paciente.pk, "odontologo": self.odonto.pk, "servicio": self.servicio.pk,
            "fecha_hora": self.manana().strftime("%Y-%m-%dT%H:%M"), "estado": "PROG"})
        self.assertRedirects(r, reverse("citas:lista"))
        self.assertEqual(Cita.objects.count(), 1)

    def test_rechaza_cita_en_el_pasado(self):
        self.client.force_login(self.recep)
        ayer = (timezone.localtime() - timedelta(days=1)).replace(hour=10, minute=0)
        r = self.client.post(reverse("citas:crear"), {
            "paciente": self.paciente.pk, "odontologo": self.odonto.pk, "servicio": self.servicio.pk,
            "fecha_hora": ayer.strftime("%Y-%m-%dT%H:%M"), "estado": "PROG"})
        self.assertContains(r, "pasado")
        self.assertEqual(Cita.objects.count(), 0)

    def test_rechaza_horario_fuera_de_atencion(self):
        self.client.force_login(self.recep)
        r = self.client.post(reverse("citas:crear"), {
            "paciente": self.paciente.pk, "odontologo": self.odonto.pk, "servicio": self.servicio.pk,
            "fecha_hora": self.manana(22).strftime("%Y-%m-%dT%H:%M"), "estado": "PROG"})
        self.assertContains(r, "08:00 a 20:00")

    def test_rechaza_cita_superpuesta(self):
        self.crear_cita(10)  # 10:00 - 11:00
        self.client.force_login(self.recep)
        datos = {"paciente": self.paciente.pk, "odontologo": self.odonto.pk,
                 "servicio": self.servicio.pk, "estado": "PROG"}
        r = self.client.post(reverse("citas:crear"), {
            **datos, "fecha_hora": self.manana(10).replace(minute=30).strftime("%Y-%m-%dT%H:%M")})
        self.assertContains(r, "ya tiene una cita")
        # otro odontólogo sí puede atender en ese horario
        r = self.client.post(reverse("citas:crear"), {
            **datos, "odontologo": self.odonto2.pk,
            "fecha_hora": self.manana(10).strftime("%Y-%m-%dT%H:%M")})
        self.assertEqual(r.status_code, 302)
        # a las 11:00 en punto el primer odontólogo ya está libre
        r = self.client.post(reverse("citas:crear"), {
            **datos, "fecha_hora": self.manana(11).strftime("%Y-%m-%dT%H:%M")})
        self.assertEqual(r.status_code, 302)

    def test_cita_cancelada_libera_el_horario(self):
        self.crear_cita(10, estado=Cita.Estado.CANCELADA)
        nueva = Cita(paciente=self.paciente, odontologo=self.odonto, servicio=self.servicio,
                     fecha_hora=self.manana(10))
        nueva.clean()  # no debe lanzar excepción

    def test_odontologo_ve_solo_su_agenda(self):
        self.crear_cita(9, self.odonto)
        self.crear_cita(9, self.odonto2)
        self.client.force_login(self.odonto)
        r = self.client.get(reverse("citas:lista"))
        self.assertEqual(len(r.context["pagina"]), 1)

    def test_cambiar_estado(self):
        cita = self.crear_cita()
        self.client.force_login(self.odonto)
        self.client.post(reverse("citas:cambiar_estado", args=[cita.pk]), {"estado": "ATEN"})
        cita.refresh_from_db()
        self.assertEqual(cita.estado, Cita.Estado.ATENDIDA)

    def test_odontologo_no_cambia_cita_de_otro(self):
        cita = self.crear_cita(odontologo=self.odonto2)
        self.client.force_login(self.odonto)
        self.client.post(reverse("citas:cambiar_estado", args=[cita.pk]), {"estado": "ATEN"})
        cita.refresh_from_db()
        self.assertEqual(cita.estado, Cita.Estado.PROGRAMADA)


class TratamientosTests(BaseTest):
    def crear_tratamiento(self):
        return Tratamiento.objects.create(
            paciente=self.paciente, servicio=self.servicio, odontologo=self.odonto,
            diagnostico="Caries", sesiones_previstas=2, fecha_inicio=date.today())

    def test_asistente_registra_seguimiento_y_avance(self):
        t = self.crear_tratamiento()
        self.client.force_login(self.asist)
        self.client.post(reverse("tratamientos:seguimiento_crear", args=[t.pk]), {
            "fecha": date.today().isoformat(), "descripcion": "Primera sesión"})
        self.assertEqual(t.seguimientos.count(), 1)
        self.assertEqual(t.avance, 50)

    def test_recepcion_no_registra_seguimiento(self):
        t = self.crear_tratamiento()
        self.client.force_login(self.recep)
        r = self.client.post(reverse("tratamientos:seguimiento_crear", args=[t.pk]), {
            "fecha": date.today().isoformat(), "descripcion": "x"})
        self.assertEqual(r.status_code, 403)

    def test_odontologo_crea_tratamiento(self):
        self.client.force_login(self.odonto)
        r = self.client.post(reverse("tratamientos:crear"), {
            "paciente": self.paciente.pk, "servicio": self.servicio.pk,
            "odontologo": self.odonto.pk, "diagnostico": "Gingivitis", "sesiones_previstas": 3,
            "estado": "CURSO", "fecha_inicio": date.today().isoformat()})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Tratamiento.objects.count(), 1)

    def test_no_elimina_servicio_con_registros(self):
        self.crear_cita()
        self.client.force_login(self.admin)
        self.client.post(reverse("tratamientos:servicio_eliminar", args=[self.servicio.pk]))
        self.assertTrue(Servicio.objects.filter(pk=self.servicio.pk).exists())


class ReportesTests(BaseTest):
    def test_reporte_con_datos(self):
        self.crear_cita(9, estado=Cita.Estado.ATENDIDA)
        self.crear_cita(14, estado=Cita.Estado.NO_ASISTIO)
        self.client.force_login(self.admin)
        r = self.client.get(reverse("reportes"))
        self.assertEqual(r.context["total_citas"], 2)
        self.assertEqual(r.context["tasa_atencion"], 50)


class ApiTests(BaseTest):
    def setUp(self):
        self.api = APIClient()

    def test_api_exige_autenticacion(self):
        self.assertIn(self.api.get("/api/servicios/").status_code, (401, 403))

    def test_listar_servicios(self):
        self.api.force_authenticate(self.asist)
        r = self.api.get("/api/servicios/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()[0]["nombre"], "Limpieza")

    def test_crud_servicios_solo_admin(self):
        self.api.force_authenticate(self.recep)
        r = self.api.post("/api/servicios/", {"nombre": "Nuevo", "precio": "50", "duracion_min": 30})
        self.assertEqual(r.status_code, 403)
        self.api.force_authenticate(self.admin)
        r = self.api.post("/api/servicios/", {"nombre": "Nuevo", "precio": "50", "duracion_min": 30})
        self.assertEqual(r.status_code, 201)
        pk = r.json()["id"]
        self.assertEqual(self.api.patch(f"/api/servicios/{pk}/", {"precio": "55"}).status_code, 200)
        self.assertEqual(self.api.delete(f"/api/servicios/{pk}/").status_code, 204)
        self.assertEqual(self.api.get(f"/api/servicios/{pk}/").status_code, 404)

    def test_precio_invalido(self):
        self.api.force_authenticate(self.admin)
        r = self.api.post("/api/servicios/", {"nombre": "Malo", "precio": "-5", "duracion_min": 30})
        self.assertEqual(r.status_code, 400)

    def test_crear_cita_por_api_y_conflicto(self):
        self.api.force_authenticate(self.recep)
        datos = {"paciente": self.paciente.pk, "odontologo": self.odonto.pk,
                 "servicio": self.servicio.pk, "fecha_hora": self.manana(15).isoformat()}
        self.assertEqual(self.api.post("/api/citas/", datos, format="json").status_code, 201)
        self.assertEqual(self.api.post("/api/citas/", datos, format="json").status_code, 400)

    def test_servicio_con_citas_responde_409(self):
        self.crear_cita()
        self.api.force_authenticate(self.admin)
        self.assertEqual(self.api.delete(f"/api/servicios/{self.servicio.pk}/").status_code, 409)
