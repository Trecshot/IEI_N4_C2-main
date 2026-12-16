"""
Configuración principal de URLs de django_core.

Incluye:
- Panel de administración de Django (/admin/)
- API REST protegida por sesión y permisos (/api/)
- Autenticación navegable de DRF (/api-auth/)
- Documentación OpenAPI automática con drf-yasg:
    - Swagger UI: /swagger/
    - ReDoc UI:   /redoc/
    - Esquema:    /swagger.json y /swagger.yaml
- Vistas web CRUD y autenticación de la app bilbioteca (/)
"""

from django.contrib import admin
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view

from bilbioteca.permissions import IsBibliotecaAdmin
from bilbioteca.urls import api_urlpatterns

schema_view = get_schema_view(
    openapi.Info(
        title='API REST — Biblioteca Digital',
        default_version='v1',
        description=(
            'Documentación automática generada con drf-yasg para la API REST '
            'del sistema de gestión bibliotecaria. Todos los endpoints de /api/ '
            'requieren sesión activa de Django y permisos asignados por grupo o usuario.'
        ),
        contact=openapi.Contact(email='soporte@biblioteca-digital.local'),
        license=openapi.License(name='Uso Académico'),
    ),
    public=True,
    permission_classes=(IsBibliotecaAdmin,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(api_urlpatterns)),
    path('api-auth/', include('rest_framework.urls')),
    re_path(
        r'^swagger(?P<format>\.json|\.yaml)$',
        schema_view.without_ui(cache_timeout=0),
        name='schema-json',
    ),
    path(
        'swagger/',
        schema_view.with_ui('swagger', cache_timeout=0),
        name='schema-swagger-ui',
    ),
    path(
        'redoc/',
        schema_view.with_ui('redoc', cache_timeout=0),
        name='schema-redoc',
    ),
    path('', include('bilbioteca.urls')),
]
