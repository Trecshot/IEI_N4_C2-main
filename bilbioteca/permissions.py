"""
Permisos de DRF y matriz centralizada de grupos y permisos Django.
"""

from rest_framework.permissions import BasePermission, DjangoModelPermissions

ALL_BIBLIOTECA_MODELS: tuple[str, ...] = (
    'pais',
    'region',
    'provincia',
    'comuna',
    'direccion',
    'biblioteca',
    'autor',
    'genero',
    'subgenero',
    'editorial',
    'idioma',
    'edicion',
    'libro',
    'estado',
    'ubicacion',
    'inventario',
    'usuario',
    'prestamo',
)

CATALOG_READONLY_MODELS: tuple[str, ...] = (
    'libro',
    'autor',
    'genero',
    'subgenero',
    'editorial',
    'idioma',
    'edicion',
    'biblioteca',
)

ALL_CRUD_ACTIONS: tuple[str, ...] = ('view', 'add', 'change', 'delete')
MANAGE_WITHOUT_DELETE_ACTIONS: tuple[str, ...] = ('view', 'add', 'change')
READONLY_ACTIONS: tuple[str, ...] = ('view',)


def _build_permission_codenames(
    app_label: str,
    models: tuple[str, ...],
    actions: tuple[str, ...],
) -> list[tuple[str, str]]:
    """Construye pares (app_label, codename) para asignar permisos a un grupo."""
    return [
        (app_label, f'{action}_{model_name}')
        for model_name in models
        for action in actions
    ]


ROLE_GROUP_PERMISSIONS: dict[str, list[tuple[str, str]]] = {
    'Administrador': (
        _build_permission_codenames('bilbioteca', ALL_BIBLIOTECA_MODELS, ALL_CRUD_ACTIONS)
        + _build_permission_codenames('auth', ('user', 'group'), ALL_CRUD_ACTIONS)
    ),
    'Bibliotecario': _build_permission_codenames(
        'bilbioteca',
        ALL_BIBLIOTECA_MODELS,
        MANAGE_WITHOUT_DELETE_ACTIONS,
    ),
    'Lector': _build_permission_codenames(
        'bilbioteca',
        CATALOG_READONLY_MODELS,
        READONLY_ACTIONS,
    ),
}


class StrictDjangoModelPermissions(DjangoModelPermissions):
    """Exige también el permiso `view_<modelo>` para solicitudes GET, HEAD y OPTIONS."""

    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }


class IsBibliotecaAdmin(BasePermission):
    """Permite acceso solo a superusuarios, staff o miembros del grupo Administrador."""

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return bool(
            user.is_superuser
            or user.is_staff
            or user.groups.filter(name='Administrador').exists()
        )
