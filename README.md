# IEI_N4_C2 – Backend Biblioteca con Django

Aplicación web y API REST para la gestión de una biblioteca, construida con **Django**, **Django REST Framework** y **MySQL/MariaDB (XAMPP)**. Incluye un **CRUD web completo mediante vistas basadas en clases (CBV)** nativas de Django, formularios personalizados (`ModelForm`), navegación entre pantallas y la API REST de evaluaciones anteriores.

## Estructura

| Carpeta / archivo | Descripción |
| --- | --- |
| `django_core/` | Configuración del proyecto (`settings.py`, `urls.py`) |
| `bilbioteca/models.py` | Modelo de datos completo (18 entidades) |
| `bilbioteca/forms.py` | Formularios `ModelForm` personalizados con widgets y atributos HTML |
| `bilbioteca/views.py` | Vistas CBV (`ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`, `InicioView`) y `ModelViewSet` de DRF |
| `bilbioteca/urls.py` | Rutas web del CRUD y router de la API REST |
| `bilbioteca/serializer.py` | Serializers para Django REST Framework |
| `bilbioteca/templates/` | Plantilla base (`base.html`), bienvenida pública (`inicio.html`) y vistas CRUD (`crud/`) |
| `bilbioteca/fixtures/` | Datos iniciales (`data_paises`, `data_regiones`, `data_provincias`, `data_comunas`, `genero`) |
| `setup_db.sql` | Script SQL para crear la base de datos, el usuario y sus permisos |
| `.env.example` | Plantilla de variables de entorno |
| `requirements.txt` | Dependencias del proyecto |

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

# 3. Crear el archivo de entorno y completar los valores
copy .env.example .env

# 4. Crear base de datos y usuario (como root en MySQL/XAMPP)
Get-Content setup_db.sql -Raw | mysql -u root -p
# (En CMD o Git Bash también puedes usar: mysql -u root -p < setup_db.sql)

# 5. Aplicar migraciones y cargar datos iniciales
python manage.py migrate
python manage.py loaddata data_paises data_regiones data_provincias data_comunas genero

# 6. Crear administrador e iniciar el servidor
python manage.py createsuperuser
python manage.py runserver
```

> [!IMPORTANT]
> El archivo `.env` contiene credenciales (`SECRET_KEY`, contraseña de la DB) y **nunca debe subirse** al repositorio; ya está en `.gitignore`.

## Variables de entorno (`.env`)

```env
DEBUG=True
SECRET_KEY=su_secret_key
DB_NAME=biblioteca_db
DB_USER=biblioteca_user
DB_PASSWORD=password_seguro
DB_HOST=localhost
DB_PORT=3306
```

## CRUD Web (CBV nativas de Django)

Todas las 18 entidades del modelo cuentan con las 5 vistas genéricas basadas en clases (**`ListView`**, **`DetailView`**, **`CreateView`**, **`UpdateView`** y **`DeleteView`**) y sus formularios personalizados en `bilbioteca/forms.py` (`ModelForm` con campos explícitos y widgets HTML como `TextInput`, `NumberInput`, `EmailInput`, `URLInput`, `PasswordInput`, `DateInput`, `DateTimeInput`, `Select`, `Textarea` y `CheckboxInput`). No se omitió ninguna entidad.

- **Vista pública de bienvenida**: http://127.0.0.1:8000/
- **Panel Admin de Django**: http://127.0.0.1:8000/admin/

### Patrón de URLs por entidad

Para cada entidad (`paises`, `regiones`, `provincias`, `comunas`, `direcciones`, `bibliotecas`, `autores`, `generos`, `subgeneros`, `editoriales`, `idiomas`, `ediciones`, `libros`, `estados`, `ubicaciones`, `inventarios`, `usuarios`, `prestamos`):

| Operación | Vista CBV | Ruta |
| --- | --- | --- |
| Listar | `ListView` | `/<entidad>/` |
| Crear | `CreateView` | `/<entidad>/crear/` |
| Ver detalle | `DetailView` | `/<entidad>/<id>/` |
| Editar | `UpdateView` | `/<entidad>/<id>/editar/` |
| Eliminar (con confirmación) | `DeleteView` | `/<entidad>/<id>/eliminar/` |

Ejemplo con géneros: `/generos/`, `/generos/crear/`, `/generos/1/`, `/generos/1/editar/`, `/generos/1/eliminar/`.

## API REST (Django REST Framework)

Cada modelo mantiene su CRUD completo (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) mediante `ModelViewSet` y `DefaultRouter`.

- **Raíz de la API**: http://127.0.0.1:8000/api/

Ejemplo: `GET /api/regiones/` lista las regiones y `GET /api/regiones/1/` obtiene una.

## Comandos útiles

| Comando | Uso |
| --- | --- |
| `python manage.py runserver` | Inicia el servidor en http://127.0.0.1:8000 |
| `python manage.py makemigrations` | Genera migraciones tras cambiar los modelos |
| `python manage.py migrate` | Aplica las migraciones a la DB |
| `python manage.py loaddata <fixture>` | Carga datos iniciales desde `bilbioteca/fixtures/` |
| `python manage.py createsuperuser` | Crea un usuario administrador |
| `python manage.py test` | Ejecuta las pruebas automatizadas |
| `deactivate` | Desactiva el ambiente virtual |
