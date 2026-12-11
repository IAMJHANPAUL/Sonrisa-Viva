[README.md](https://github.com/user-attachments/files/36196883/README.md)
# Clínica Dental Sonrisa Viva – Sistema de información web

Sistema piloto desarrollado con **Django** y **Django REST Framework** para integrar la gestión de
pacientes, la agenda de citas, el seguimiento de tratamientos y reportes básicos de la clínica.

> Proyecto final – *Desarrollo de los componentes de la capa de vista*.
> Adaptado a partir del proyecto base *Artesanas del Valle* trabajado en clase.

## Requisitos

- Python 3.12 o superior
- pip

## Instalación y ejecución

```bash
# 1. Crear y activar el entorno virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Crear la base de datos
python manage.py migrate

# 4. (Opcional) Cargar datos de demostración
python manage.py cargar_datos_demo

# 5. Ejecutar el servidor
python manage.py runserver
```

Abrir <http://127.0.0.1:8000/>. El ZIP ya incluye `db.sqlite3` con los datos de demostración
cargados; si prefiere empezar de cero, elimínelo y ejecute los pasos 3 y 4.

### Usuarios de demostración

Contraseña de todos: `Sonrisa2026!`

| Usuario      | Rol            |
|--------------|----------------|
| `admin`      | Administrador  |
| `dr.paredes` | Odontólogo     |
| `dra.quispe` | Odontólogo     |
| `recepcion`  | Recepcionista  |
| `asistente`  | Asistente      |

Los usuarios y sus roles se administran en `/admin/` (modelo *Usuarios*, sección *Perfil de usuario*).

## Roles y permisos

| Funcionalidad                          | Admin | Odontólogo | Recepción | Asistente |
|----------------------------------------|:-----:|:----------:|:---------:|:---------:|
| Consultar pacientes, citas, tratamientos y servicios | ✔ | ✔ (agenda propia) | ✔ | ✔ |
| Registrar / editar pacientes           | ✔ | – | ✔ | – |
| Programar / editar citas               | ✔ | – | ✔ | – |
| Cambiar estado de una cita             | ✔ | solo propias | ✔ | – |
| Crear / editar tratamientos            | ✔ | ✔ | – | – |
| Registrar seguimiento de tratamiento   | ✔ | ✔ | – | ✔ |
| Gestionar catálogo de servicios        | ✔ | – | – | – |
| Reportes                               | ✔ | – | – | – |

## Estructura del proyecto

```
config/                 Configuración de Django (settings, urls)
apps/
  core/                 Inicio, roles (PerfilUsuario), reportes, API REST, plantillas base y CSS
  pacientes/            Modelo Paciente y su gestión
  citas/                Modelo Cita (con validación de horarios) y agenda
  tratamientos/         Servicio, Tratamiento y Seguimiento
manage.py
requirements.txt
```

## Modelo de datos

`User` 1—1 `PerfilUsuario` · `Paciente` 1—N `Cita` · `Paciente` 1—N `Tratamiento` ·
`Servicio` 1—N `Cita` · `Servicio` 1—N `Tratamiento` · `User (odontólogo)` 1—N `Cita` y `Tratamiento` ·
`Tratamiento` 1—N `Seguimiento`.

## API REST

Requiere autenticación (sesión o Basic Auth). Lectura para todo el personal; escritura según rol.

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET, POST | `/api/servicios/` | Listar / crear servicios (crear: administrador) |
| GET, PUT, PATCH, DELETE | `/api/servicios/<id>/` | Detalle, edición y eliminación de un servicio |
| GET, POST | `/api/pacientes/` | Listar / registrar pacientes (recepción) |
| GET, PUT, PATCH | `/api/pacientes/<id>/` | Detalle y edición de un paciente |
| GET, POST | `/api/citas/` | Listar / programar citas (recepción) |
| GET, PUT, PATCH, DELETE | `/api/citas/<id>/` | Detalle, edición y eliminación de una cita |

## Pruebas

```bash
python manage.py test
```

Incluye 31 pruebas: autenticación, control de acceso por rol, validación de citas superpuestas,
seguimiento de tratamientos, reportes y API REST.

## Alcance

Incluye: pacientes, agenda de citas, seguimiento de tratamientos, catálogo de servicios, roles,
reportes básicos y API REST. **No incluye** (futuras versiones): pagos y facturación, recordatorios
automáticos por correo/SMS, historia clínica detallada (odontograma) ni gestión de varias sedes.
