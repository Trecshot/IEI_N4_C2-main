"""
Pruebas automatizadas para Evaluación N.° 4:
- Login y logout mediante sesiones de Django
- Protección de vistas con LoginRequiredMixin y PermissionRequiredMixin
- Grupos y permisos (comando setup_roles)
- Control de acceso en CRUD web y API REST (HTTP 200 / 302 / 403)
- Documentación automática Swagger y ReDoc con drf-yasg
- Seguridad de contraseñas y configuración de cookies/sesiones
"""

import io
import secrets
from datetime import date

from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .forms import UsuarioForm
from .models import Biblioteca, Genero, Usuario


class SeguridadYDocumentacionTestCase(TestCase):
    """Verifica autenticación, autorización basada en permisos y drf-yasg."""

    def setUp(self) -> None:
        call_command('setup_roles', stdout=io.StringIO())
        self.test_password = secrets.token_urlsafe(16)

        self.admin_user = User.objects.create_user(
            username='admin_grupo',
            password=self.test_password,
        )
        self.admin_user.groups.add(Group.objects.get(name='Administrador'))

        self.bibliotecario_user = User.objects.create_user(
            username='bibliotecario_test',
            password=self.test_password,
        )
        self.bibliotecario_user.groups.add(Group.objects.get(name='Bibliotecario'))

        self.lector_user = User.objects.create_user(
            username='lector_test',
            password=self.test_password,
        )
        self.lector_user.groups.add(Group.objects.get(name='Lector'))

        self.genero = Genero.objects.create(
            genero='Narrativa',
            descripcion='Obras narrativas clásicas y contemporáneas',
            habilitado=True,
        )
        self.biblioteca = Biblioteca.objects.create(
            nombre='Biblioteca Central',
            habilitado=True,
        )

    def test_setup_roles_es_idempotente_y_asigna_permisos(self) -> None:
        call_command('setup_roles', stdout=io.StringIO())
        admin_group = Group.objects.get(name='Administrador')
        biblio_group = Group.objects.get(name='Bibliotecario')
        lector_group = Group.objects.get(name='Lector')

        self.assertEqual(admin_group.permissions.count(), 80)
        self.assertEqual(biblio_group.permissions.count(), 54)
        self.assertEqual(lector_group.permissions.count(), 8)

    def test_login_y_logout_exitosos_con_sesiones(self) -> None:
        login_url = reverse('login')
        response = self.client.post(
            login_url,
            {'username': 'lector_test', 'password': self.test_password},
        )
        self.assertRedirects(response, reverse('inicio'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertIn('_auth_user_id', self.client.session)

        logout_response = self.client.post(reverse('logout'))
        self.assertRedirects(logout_response, reverse('inicio'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_invalido_rechaza_acceso(self) -> None:
        response = self.client.post(
            reverse('login'),
            {'username': 'lector_test', 'password': 'clave_incorrecta_xyz'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_anonimo_redirigido_a_login_en_vistas_protegidas(self) -> None:
        libro_list_url = reverse('libro_list')
        response = self.client.get(libro_list_url)
        self.assertRedirects(response, f"{reverse('login')}?next={libro_list_url}")

        api_response = self.client.get('/api/libros/')
        self.assertEqual(api_response.status_code, 403)

    def test_lector_accede_a_catalogo_y_recibe_403_en_recursos_restringidos(self) -> None:
        self.client.force_login(self.lector_user)

        self.assertEqual(self.client.get(reverse('libro_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('genero_list')).status_code, 200)
        self.assertEqual(self.client.get('/api/generos/').status_code, 200)

        # Permisos insuficientes en CRUD web -> HTTP 403 con plantilla personalizada
        create_response = self.client.get(reverse('genero_create'))
        self.assertEqual(create_response.status_code, 403)
        self.assertContains(create_response, 'Acceso denegado', status_code=403)

        usuarios_response = self.client.get(reverse('usuario_list'))
        self.assertEqual(usuarios_response.status_code, 403)

        # Permisos insuficientes en API REST -> HTTP 403
        self.assertEqual(self.client.get('/api/usuarios/').status_code, 403)
        api_create = self.client.post(
            '/api/generos/',
            {'genero': 'Poesía', 'descripcion': 'Verso', 'habilitado': True},
            content_type='application/json',
        )
        self.assertEqual(api_create.status_code, 403)

    def test_bibliotecario_puede_crear_y_editar_pero_no_eliminar(self) -> None:
        self.client.force_login(self.bibliotecario_user)

        create_web = self.client.post(
            reverse('genero_create'),
            {'genero': 'Ensayo', 'descripcion': 'Textos ensayísticos', 'habilitado': True},
        )
        self.assertRedirects(create_web, reverse('genero_list'))
        self.assertTrue(Genero.objects.filter(genero='Ensayo').exists())

        api_patch = self.client.patch(
            f'/api/generos/{self.genero.pk}/',
            {'descripcion': 'Descripción actualizada'},
            content_type='application/json',
        )
        self.assertEqual(api_patch.status_code, 200)

        # Sin permiso delete -> HTTP 403 en web y API
        self.assertEqual(
            self.client.get(reverse('genero_delete', args=[self.genero.pk])).status_code,
            403,
        )
        self.assertEqual(
            self.client.delete(f'/api/generos/{self.genero.pk}/').status_code,
            403,
        )

    def test_administrador_tiene_acceso_crud_completo(self) -> None:
        self.client.force_login(self.admin_user)

        api_create = self.client.post(
            '/api/generos/',
            {'genero': 'Teatro', 'descripcion': 'Obras dramáticas', 'habilitado': True},
            content_type='application/json',
        )
        self.assertEqual(api_create.status_code, 201)
        created_id = api_create.json()['id']

        api_delete = self.client.delete(f'/api/generos/{created_id}/')
        self.assertEqual(api_delete.status_code, 204)

    def test_swagger_y_redoc_operativos(self) -> None:
        # Anónimo, Lector y Bibliotecario reciben 403 en documentación OpenAPI
        for url in (
            reverse('schema-swagger-ui'),
            reverse('schema-redoc'),
            '/swagger.json',
            '/swagger.yaml',
        ):
            self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.lector_user)
        inicio_lector = self.client.get(reverse('inicio'))
        self.assertNotContains(inicio_lector, reverse('schema-swagger-ui'))
        self.assertNotContains(inicio_lector, reverse('schema-redoc'))
        self.assertEqual(self.client.get(reverse('schema-swagger-ui')).status_code, 403)
        self.assertEqual(self.client.get(reverse('schema-redoc')).status_code, 403)
        self.assertEqual(self.client.get('/swagger.json').status_code, 403)
        self.assertEqual(self.client.get('/swagger.yaml').status_code, 403)

        self.client.force_login(self.bibliotecario_user)
        self.assertEqual(self.client.get(reverse('schema-swagger-ui')).status_code, 403)
        self.assertEqual(self.client.get(reverse('schema-redoc')).status_code, 403)

        # Administrador accede correctamente a Swagger, ReDoc y esquemas
        self.client.force_login(self.admin_user)
        inicio_admin = self.client.get(reverse('inicio'))
        self.assertContains(inicio_admin, reverse('schema-swagger-ui'))
        self.assertContains(inicio_admin, reverse('schema-redoc'))

        swagger_ui = self.client.get(reverse('schema-swagger-ui'))
        self.assertEqual(swagger_ui.status_code, 200)
        self.assertContains(swagger_ui, 'swagger-ui')

        redoc_ui = self.client.get(reverse('schema-redoc'))
        self.assertEqual(redoc_ui.status_code, 200)
        self.assertContains(redoc_ui, 'redoc')

        schema_json = self.client.get('/swagger.json')
        self.assertEqual(schema_json.status_code, 200)
        spec = schema_json.json()
        self.assertEqual(spec['info']['title'], 'API REST — Biblioteca Digital')
        self.assertEqual(spec['basePath'], '/api')
        self.assertIn('/libros/', spec['paths'])
        self.assertIn('/usuarios/', spec['paths'])
        self.assertIn('/prestamos/', spec['paths'])

        schema_yaml = self.client.get('/swagger.yaml')
        self.assertEqual(schema_yaml.status_code, 200)

    def test_usuario_hashea_contrasenia_y_no_la_expone_en_api(self) -> None:
        raw_secret = secrets.token_urlsafe(12)
        form = UsuarioForm(
            data={
                'nombre': 'Ana Pérez',
                'rut': '12.345.678-9',
                'correo': 'ana@example.com',
                'telefono': '+56911112222',
                'fecha_nacimiento': date(1998, 5, 10),
                'contrasenia': raw_secret,
                'biblioteca': self.biblioteca.pk,
                'habilitado': True,
            }
        )
        self.assertTrue(form.is_valid(), form.errors)
        usuario = form.save()
        self.assertNotEqual(usuario.contrasenia, raw_secret)
        self.assertTrue(check_password(raw_secret, usuario.contrasenia))

        self.client.force_login(self.admin_user)
        api_get = self.client.get(f'/api/usuarios/{usuario.pk}/')
        self.assertEqual(api_get.status_code, 200)
        self.assertNotIn('contrasenia', api_get.json())

        api_secret = secrets.token_urlsafe(12)
        api_post = self.client.post(
            '/api/usuarios/',
            {
                'nombre': 'Carlos López',
                'rut': '19.876.543-2',
                'correo': 'carlos@example.com',
                'fecha_nacimiento': '1995-03-15',
                'contrasenia': api_secret,
                'biblioteca': self.biblioteca.pk,
                'habilitado': True,
            },
            content_type='application/json',
        )
        self.assertEqual(api_post.status_code, 201)
        self.assertNotIn('contrasenia', api_post.json())
        created_usuario = Usuario.objects.get(pk=api_post.json()['id'])
        self.assertNotEqual(created_usuario.contrasenia, api_secret)
        self.assertTrue(check_password(api_secret, created_usuario.contrasenia))

    def test_configuracion_segura_de_cookies_y_sesiones(self) -> None:
        self.assertTrue(settings.SESSION_COOKIE_HTTPONLY)
        self.assertEqual(settings.SESSION_COOKIE_SAMESITE, 'Strict')
        self.assertTrue(settings.CSRF_COOKIE_HTTPONLY)
        self.assertEqual(settings.CSRF_COOKIE_SAMESITE, 'Strict')
        self.assertTrue(settings.SECURE_CONTENT_TYPE_NOSNIFF)
        self.assertEqual(settings.X_FRAME_OPTIONS, 'DENY')
