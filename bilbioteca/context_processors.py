"""
Procesador de contexto para exponer información de grupos y permisos del usuario activo.
"""

from typing import Any

from django.contrib.auth.models import AbstractBaseUser, AnonymousUser
from django.http import HttpRequest

UserLike = AbstractBaseUser | AnonymousUser | None


def get_user_role(user: UserLike) -> str:
    """Devuelve el identificador de rol principal del usuario según permisos y grupos Django."""
    if not user or not user.is_authenticated:
        return 'anon'
    if user.is_superuser or user.is_staff or user.groups.filter(name='Administrador').exists():
        return 'admin'
    if user.groups.filter(name='Bibliotecario').exists():
        return 'bibliotecario'
    if user.groups.filter(name='Lector').exists():
        return 'lector'
    return 'personalizado'


def get_user_role_label(user: UserLike) -> str:
    """Devuelve una etiqueta legible del rol o los grupos asignados al usuario."""
    if not user or not user.is_authenticated:
        return ''
    if user.is_superuser:
        return 'Superusuario'
    group_names = list(user.groups.values_list('name', flat=True))
    if group_names:
        return ', '.join(group_names)
    if user.is_staff:
        return 'Staff'
    return 'Usuario autenticado'


def _has_any_write_permission(user: UserLike) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return any(
        perm.startswith(('bilbioteca.add_', 'bilbioteca.change_', 'bilbioteca.delete_'))
        for perm in user.get_all_permissions()
    )


def role_context(request: HttpRequest) -> dict[str, Any]:
    user = getattr(request, 'user', None)
    role = get_user_role(user)
    return {
        'user_role': role,
        'user_role_label': get_user_role_label(user),
        'can_manage': _has_any_write_permission(user),
        'can_view_api_docs': role == 'admin',
        'is_admin_role': bool(user and user.is_authenticated and (user.is_superuser or user.is_staff)),
    }
