def get_user_role(user):
    if not user or not user.is_authenticated:
        return 'anon'
    if user.is_superuser or user.is_staff:
        return 'admin'
    if user.groups.filter(name='Bibliotecario').exists():
        return 'bibliotecario'
    return 'lector'


def role_context(request):
    role = get_user_role(getattr(request, 'user', None))
    labels = {
        'admin': 'Administrador',
        'bibliotecario': 'Bibliotecario',
        'lector': 'Lector',
        'anon': '',
    }
    return {
        'user_role': role,
        'user_role_label': labels[role],
        'can_manage': role in ('admin', 'bibliotecario'),
        'is_admin_role': role == 'admin',
    }
