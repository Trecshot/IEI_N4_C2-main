# IEI_N4_C2 – Backend Biblioteca con Django (Evaluación N.° 4)

Aplicación web y API REST para la gestión de una biblioteca, construida con **Django**, **Django REST Framework**, **drf-yasg (Swagger & ReDoc)** y **MySQL/MariaDB (XAMPP)**.

Incorpora **autenticación basada en sesiones de Django**, **control de acceso mediante grupos y permisos (`LoginRequiredMixin`, `PermissionRequiredMixin` y `StrictDjangoModelPermissions`)**, **configuración segura de credenciales y `SECRET_KEY`**, y **documentación OpenAPI automática**.

## Estructura del proyecto

| Carpeta / archivo | Descripción |
| --- | --- |
| `django_core/settings.py` | Configuración con `.env`, validación de `SECRET_KEY`, sesiones/cookies seguras, DRF y `drf-yasg` |
| `django_core/urls.py` | Rutas globales (`/admin/`, `/api/`, `/api-auth/`, `/swagger/`, `/redoc/`, web CRUD) |
| `bilbioteca/models.py` | Modelo de datos completo (18 entidades) |
| `bilbioteca/permissions.py` | Permisos estrictos de DRF (`StrictDjangoModelPermissions`) y matriz de grupos (`ROLE_GROUP_PERMISSIONS`) |
| `bilbioteca/management/commands/setup_roles.py` | Comando idempotente para crear los grupos `Administrador`, `Bibliotecario` y `Lector` con sus permisos Django |
| `bilbioteca/forms.py` | Formularios `ModelForm` personalizados, `BibliotecaLoginForm` y hasheo seguro de contraseñas |
| `bilbioteca/views.py` | Vistas CBV protegidas con `LoginRequiredMixin` y `PermissionRequiredMixin`, autenticación y `ModelViewSet` de DRF |
| `bilbioteca/serializer.py` | Serializers de DRF (con hasheo y `write_only` para contraseñas de `Usuario`) |
| `bilbioteca/templates/` | Plantillas (`base.html`, `inicio.html`, `registration/login.html`, `403.html`, `404.html`, `crud/`) |
| `bilbioteca/tests.py` | Pruebas automatizadas de autenticación, permisos, grupos, seguridad y `drf-yasg` |
| `bilbioteca/fixtures/` | Datos iniciales (`data_paises`, `data_regiones`, `data_provincias`, `data_comunas`, `genero`) |
| `setup_db.sql` | Script SQL para crear base de datos, usuario y privilegios |
| `.env.example` | Plantilla de variables de entorno (sin secretos reales) |
| `requirements.txt` | Dependencias exactas del proyecto (incluyendo `drf-yasg`) |

## Instalación rápida

```powershell
# 1. Crear y activar el ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# Si PowerShell bloquea la activación:
Set-ExecutionPolicy Bypass -Scope CurrentUser

# 2. Instalar dependencias
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3. Crear el archivo .env a partir de la plantilla
copy .env.example .env

# 4. Generar una SECRET_KEY segura y copiarla en .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# 5. Crear base de datos y usuario en MySQL/MariaDB (ajuste la contraseña antes de ejecutar)
Get-Content setup_db.sql -Raw | mysql -u root -p
# (En CMD o Git Bash también puede usar: mysql -u root -p < setup_db.sql)

# 6. Aplicar migraciones y cargar datos iniciales
python manage.py migrate
python manage.py loaddata data_paises data_regiones data_provincias data_comunas genero

# 7. Crear grupos y asignar permisos Django (Administrador, Bibliotecario, Lector)
python manage.py setup_roles

# 8. Crear superusuario e iniciar el servidor
python manage.py createsuperuser
python manage.py runserver
```

> [!IMPORTANT]
> El archivo `.env` contiene credenciales (`SECRET_KEY`, `DB_PASSWORD`) y **nunca debe subirse** al repositorio; está excluido en `.gitignore`. Además, `django_core/settings.py` valida al inicio que `SECRET_KEY` no esté vacía ni conserve un valor de ejemplo.

## Seguridad, Autenticación y Sesiones

- **Login y Logout**:
  - Inicio de sesión: `http://127.0.0.1:8000/login/`
  - Cierre de sesión (`POST` con CSRF): `http://127.0.0.1:8000/logout/`
- **Sesiones de Django**:
  - Almacenadas en base de datos (`django.contrib.sessions.backends.db`).
  - Cookies endurecidas con `SESSION_COOKIE_HTTPONLY = True`, `CSRF_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = 'Strict'`, `CSRF_COOKIE_SAMESITE = 'Strict'`, `SESSION_COOKIE_SECURE = not DEBUG` y tiempo de expiración configurable (`SESSION_COOKIE_AGE`).
- **Protección de vistas web (CBV)**:
  - Todas las vistas CRUD (90 vistas para las 18 entidades) heredan de `BasePermissionMixin(LoginRequiredMixin, PermissionRequiredMixin)`:
    - Usuario no autenticado -> redirige a `/login/?next=<ruta>` (HTTP `302`).
    - Usuario autenticado sin permiso suficiente -> lanza `PermissionDenied` y renderiza `403.html` con estado **HTTP `403 Forbidden`**.
- **Protección de API REST (DRF)**:
  - Autenticación mediante `SessionAuthentication`.
  - Autorización mediante `StrictDjangoModelPermissions`, que valida `view_<modelo>` en `GET/HEAD/OPTIONS`, `add_<modelo>` en `POST`, `change_<modelo>` en `PUT/PATCH` y `delete_<modelo>` en `DELETE`.

## Grupos y Permisos (`setup_roles`)

Al ejecutar `python manage.py setup_roles` se crean/actualizan tres grupos administrables desde `http://127.0.0.1:8000/admin/auth/group/`:

| Grupo | Permisos asignados | Cantidad |
| --- | --- | --- |
| **Administrador** | `view`, `add`, `change`, `delete` sobre las 18 entidades de `bilbioteca` y sobre `auth.User` y `auth.Group` | 80 permisos |
| **Bibliotecario** | `view`, `add`, `change` sobre las 18 entidades de `bilbioteca` (sin permisos de eliminación `delete`) | 54 permisos |
| **Lector** | Solo `view` sobre el catálogo público (`libro`, `autor`, `genero`, `subgenero`, `editorial`, `idioma`, `edicion`, `biblioteca`) | 8 permisos |

Desde el panel de administración (`/admin/auth/user/` y `/admin/auth/group/`) es posible crear usuarios, asignarlos a grupos o modificar permisos granulares en tiempo real. Tanto los menús/botones de la interfaz como los controles de acceso del servidor se adaptan automáticamente a los permisos asignados.

## Documentación de APIs (`drf-yasg`)

La documentación OpenAPI se genera automáticamente a partir de todos los `ModelViewSet` y serializers:

| Recurso | URL |
| --- | --- |
| **Swagger UI** | `http://127.0.0.1:8000/swagger/` |
| **ReDoc** | `http://127.0.0.1:8000/redoc/` |
| **Esquema OpenAPI JSON** | `http://127.0.0.1:8000/swagger.json` |
| **Esquema OpenAPI YAML** | `http://127.0.0.1:8000/swagger.yaml` |
| **Raíz API REST (DRF)** | `http://127.0.0.1:8000/api/` |

## CRUD Web (18 Entidades)

Para cada entidad (`paises`, `regiones`, `provincias`, `comunas`, `direcciones`, `bibliotecas`, `autores`, `generos`, `subgeneros`, `editoriales`, `idiomas`, `ediciones`, `libros`, `estados`, `ubicaciones`, `inventarios`, `usuarios`, `prestamos`):

| Operación | Vista CBV | Permiso Django requerido | Ruta |
| --- | --- | --- | --- |
| Listar | `ListView` | `bilbioteca.view_<modelo>` | `/<entidad>/` |
| Ver detalle | `DetailView` | `bilbioteca.view_<modelo>` | `/<entidad>/<id>/` |
| Crear | `CreateView` | `bilbioteca.add_<modelo>` | `/<entidad>/crear/` |
| Editar | `UpdateView` | `bilbioteca.change_<modelo>` | `/<entidad>/<id>/editar/` |
| Eliminar | `DeleteView` | `bilbioteca.delete_<modelo>` | `/<entidad>/<id>/eliminar/` |

## Pruebas automatizadas

```powershell
python manage.py test -v 2
```

Las pruebas en `bilbioteca/tests.py` verifican:
1. Idempotencia y asignación de permisos de `setup_roles`.
2. Login y logout con sesiones de Django (y rechazo de credenciales inválidas).
3. Redirección a `/login/` para usuarios anónimos (`LoginRequiredMixin`) y bloqueo en `/api/`.
4. Control de acceso por permisos (`Lector`, `Bibliotecario`, `Administrador`) incluyendo respuestas **HTTP 403**.
5. Operatividad de Swagger (`/swagger/`, `/swagger.json`, `/swagger.yaml`) y ReDoc (`/redoc/`).
6. Hasheo seguro de contraseñas en `UsuarioForm` y `UsuarioSerializer`, y configuración de cookies/sesiones.

## Comandos útiles

| Comando | Uso |
| --- | --- |
| `python manage.py runserver` | Inicia el servidor en `http://127.0.0.1:8000` |
| `python manage.py makemigrations` | Genera migraciones tras cambios en modelos |
| `python manage.py migrate` | Aplica las migraciones en la base de datos |
| `python manage.py loaddata <fixture>` | Carga datos iniciales desde `bilbioteca/fixtures/` |
| `python manage.py setup_roles` | Crea o actualiza los grupos y permisos Django |
| `python manage.py createsuperuser` | Crea un superusuario administrador |
| `python manage.py test -v 2` | Ejecuta las pruebas automatizadas |
