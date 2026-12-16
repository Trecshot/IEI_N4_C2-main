"""
Comando de gestión para crear y sincronizar grupos y permisos en Django.

Uso:
    python manage.py setup_roles
"""

from typing import Any

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from bilbioteca.permissions import ROLE_GROUP_PERMISSIONS


class Command(BaseCommand):
    help = 'Crea o actualiza los grupos (Administrador, Bibliotecario, Lector) con sus permisos Django.'

    def handle(self, *args: Any, **options: Any) -> None:
        for group_name, perm_specs in ROLE_GROUP_PERMISSIONS.items():
            group, created = Group.objects.get_or_create(name=group_name)
            permissions, missing = self._resolve_permissions(perm_specs)
            group.permissions.set(permissions)

            action_label = 'creado' if created else 'actualizado'
            self.stdout.write(
                self.style.SUCCESS(
                    f'Grupo "{group_name}" {action_label} con {len(permissions)} permisos asignados.'
                )
            )
            if missing:
                self.stdout.write(
                    self.style.WARNING(
                        f'  Permisos no encontrados para "{group_name}": {", ".join(missing)}'
                    )
                )

    def _resolve_permissions(
        self,
        perm_specs: list[tuple[str, str]],
    ) -> tuple[list[Permission], list[str]]:
        resolved: list[Permission] = []
        missing: list[str] = []
        for app_label, codename in perm_specs:
            perm = Permission.objects.filter(
                content_type__app_label=app_label,
                codename=codename,
            ).first()
            if perm is None:
                missing.append(f'{app_label}.{codename}')
                continue
            resolved.append(perm)
        return resolved, missing
