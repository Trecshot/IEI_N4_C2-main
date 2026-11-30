from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import (
    Autor,
    Biblioteca,
    Comuna,
    Direccion,
    Edicion,
    Editorial,
    Estado,
    Genero,
    Idioma,
    Inventario,
    Libro,
    Pais,
    Prestamo,
    Provincia,
    Region,
    SubGenero,
    Ubicacion,
    Usuario,
)


class BibliotecaLoginForm(AuthenticationForm):
    ROL_CHOICES = [
        ('admin', 'Administrador (Acceso total)'),
        ('bibliotecario', 'Bibliotecario (Gestión de biblioteca)'),
        ('lector', 'Lector (Consulta de catálogo)'),
    ]

    rol = forms.ChoiceField(
        label='¿Con qué rol ingresas?',
        choices=ROL_CHOICES,
        initial='admin',
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
    )

    username = forms.CharField(
        label='Usuario',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: admin, bibliotecario o lector',
            'autofocus': True,
        }),
    )

    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tu contraseña',
        }),
    )

    error_messages = {
        'invalid_login': 'Usuario o contraseña incorrectos. Verifica tus credenciales.',
        'inactive': 'Esta cuenta está inactiva.',
    }

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        rol = self.cleaned_data.get('rol')
        if rol == 'admin' and not (user.is_superuser or user.is_staff):
            raise forms.ValidationError(
                'Tu cuenta no tiene permisos de Administrador. Selecciona el rol correspondiente.',
                code='role_mismatch',
            )
        if rol == 'bibliotecario' and not (
            user.is_superuser or user.is_staff or user.groups.filter(name='Bibliotecario').exists()
        ):
            raise forms.ValidationError(
                'Tu cuenta no pertenece al rol de Bibliotecario. Ingresa como Lector.',
                code='role_mismatch',
            )


class BaseBibliotecaForm(forms.ModelForm):
    """Clase base para marcar como opcionales los campos nullable del modelo."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            model_field = self._meta.model._meta.get_field(name)
            if getattr(model_field, 'null', False):
                field.required = False


class PaisForm(BaseBibliotecaForm):
    class Meta:
        model = Pais
        fields = ['nombre', 'nacionalidad', 'iso_2', 'iso_3', 'habilitado']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Chile',
                'maxlength': 50,
            }),
            'nacionalidad': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Chilena',
                'maxlength': 30,
            }),
            'iso_2': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: CL',
                'maxlength': 2,
            }),
            'iso_3': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: CHL',
                'maxlength': 3,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class RegionForm(BaseBibliotecaForm):
    class Meta:
        model = Region
        fields = ['codigo', 'region', 'habilitado']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 13',
                'maxlength': 2,
            }),
            'region': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Región Metropolitana de Santiago',
                'maxlength': 60,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class ProvinciaForm(BaseBibliotecaForm):
    class Meta:
        model = Provincia
        fields = ['codigo', 'provincia', 'region', 'habilitado']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 131',
                'maxlength': 3,
            }),
            'provincia': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Santiago',
                'maxlength': 50,
            }),
            'region': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class ComunaForm(BaseBibliotecaForm):
    class Meta:
        model = Comuna
        fields = ['codigo', 'comuna', 'provincia', 'habilitado']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 13101',
                'maxlength': 5,
            }),
            'comuna': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Santiago',
                'maxlength': 60,
            }),
            'provincia': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class DireccionForm(BaseBibliotecaForm):
    class Meta:
        model = Direccion
        fields = ['comuna', 'calle', 'numero', 'departamento', 'habilitado']
        widgets = {
            'comuna': forms.Select(attrs={
                'class': 'form-select',
            }),
            'calle': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Av. Libertador Bernardo O\'Higgins',
                'maxlength': 100,
            }),
            'numero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 1234',
                'maxlength': 10,
            }),
            'departamento': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Oficina 201 (opcional)',
                'maxlength': 10,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class BibliotecaForm(BaseBibliotecaForm):
    class Meta:
        model = Biblioteca
        fields = ['nombre', 'web', 'correo', 'telefono', 'direccion', 'habilitado']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Biblioteca Central',
                'maxlength': 50,
            }),
            'web': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://www.biblioteca.cl',
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'contacto@biblioteca.cl',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: +56 2 2345 6789',
                'maxlength': 15,
            }),
            'direccion': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class AutorForm(BaseBibliotecaForm):
    class Meta:
        model = Autor
        fields = [
            'nombre',
            'pseudonimo',
            'nacionalidad',
            'fecha_nacimiento',
            'fecha_defuncion',
            'biografia',
            'habilitado',
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Isabel Allende Llona',
                'maxlength': 100,
            }),
            'pseudonimo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Pseudónimo literario (opcional)',
                'maxlength': 50,
            }),
            'nacionalidad': forms.Select(attrs={
                'class': 'form-select',
            }),
            'fecha_nacimiento': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                },
            ),
            'fecha_defuncion': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                },
            ),
            'biografia': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Breve biografía del autor...',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class GeneroForm(BaseBibliotecaForm):
    class Meta:
        model = Genero
        fields = ['genero', 'descripcion', 'habilitado']
        widgets = {
            'genero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Narrativa',
                'maxlength': 30,
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción del género literario...',
                'maxlength': 255,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class SubGeneroForm(BaseBibliotecaForm):
    class Meta:
        model = SubGenero
        fields = ['subgenero', 'descripcion', 'genero', 'habilitado']
        widgets = {
            'subgenero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Ciencia Ficción',
                'maxlength': 30,
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción del subgénero...',
                'maxlength': 255,
            }),
            'genero': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class EditorialForm(BaseBibliotecaForm):
    class Meta:
        model = Editorial
        fields = ['nombre', 'web', 'correo', 'telefono', 'direccion', 'habilitado']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Editorial Planeta',
                'maxlength': 50,
            }),
            'web': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://www.editorial.cl',
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'contacto@editorial.cl',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: +56 2 2987 6543',
                'maxlength': 15,
            }),
            'direccion': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class IdiomaForm(BaseBibliotecaForm):
    class Meta:
        model = Idioma
        fields = ['idioma', 'habilitado']
        widgets = {
            'idioma': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Español',
                'maxlength': 30,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class EdicionForm(BaseBibliotecaForm):
    class Meta:
        model = Edicion
        fields = ['fecha_edicion', 'editorial', 'idioma', 'habilitado']
        widgets = {
            'fecha_edicion': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                },
            ),
            'editorial': forms.Select(attrs={
                'class': 'form-select',
            }),
            'idioma': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class LibroForm(BaseBibliotecaForm):
    class Meta:
        model = Libro
        fields = [
            'titulo',
            'paginas',
            'autor',
            'subgenero',
            'edicion',
            'biblioteca',
            'habilitado',
        ]
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: La casa de los espíritus',
                'maxlength': 150,
            }),
            'paginas': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 450',
                'min': 1,
            }),
            'autor': forms.Select(attrs={
                'class': 'form-select',
            }),
            'subgenero': forms.Select(attrs={
                'class': 'form-select',
            }),
            'edicion': forms.Select(attrs={
                'class': 'form-select',
            }),
            'biblioteca': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class EstadoForm(BaseBibliotecaForm):
    class Meta:
        model = Estado
        fields = ['estado', 'descripcion', 'habilitado']
        widgets = {
            'estado': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Disponible',
                'maxlength': 30,
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción del estado físico del ejemplar...',
                'maxlength': 255,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class UbicacionForm(BaseBibliotecaForm):
    class Meta:
        model = Ubicacion
        fields = ['codigo', 'ubicacion', 'descripcion', 'habilitado']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: EST-A01',
                'maxlength': 15,
            }),
            'ubicacion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Estantería A - Piso 1',
                'maxlength': 50,
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Referencia o detalle de la ubicación...',
                'maxlength': 255,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class InventarioForm(BaseBibliotecaForm):
    class Meta:
        model = Inventario
        fields = ['libro', 'estado', 'ubicacion', 'gtin', 'habilitado']
        widgets = {
            'libro': forms.Select(attrs={
                'class': 'form-select',
            }),
            'estado': forms.Select(attrs={
                'class': 'form-select',
            }),
            'ubicacion': forms.Select(attrs={
                'class': 'form-select',
            }),
            'gtin': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 9788401352836',
                'maxlength': 50,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class UsuarioForm(BaseBibliotecaForm):
    class Meta:
        model = Usuario
        fields = [
            'nombre',
            'rut',
            'correo',
            'telefono',
            'nacionalidad',
            'fecha_nacimiento',
            'contrasenia',
            'direccion',
            'biblioteca',
            'habilitado',
        ]
        labels = {
            'contrasenia': 'Contraseña',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Juan Pérez González',
                'maxlength': 150,
            }),
            'rut': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 12.345.678-9',
                'maxlength': 12,
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'usuario@correo.cl',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: +56 9 8765 4321',
                'maxlength': 15,
            }),
            'nacionalidad': forms.Select(attrs={
                'class': 'form-select',
            }),
            'fecha_nacimiento': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                },
            ),
            'contrasenia': forms.PasswordInput(
                render_value=True,
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ingrese una contraseña',
                    'maxlength': 128,
                },
            ),
            'direccion': forms.Select(attrs={
                'class': 'form-select',
            }),
            'biblioteca': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class PrestamoForm(BaseBibliotecaForm):
    class Meta:
        model = Prestamo
        fields = ['libro', 'lector', 'fecha_devolucion', 'fecha_retorno']
        widgets = {
            'libro': forms.Select(attrs={
                'class': 'form-select',
            }),
            'lector': forms.Select(attrs={
                'class': 'form-select',
            }),
            'fecha_devolucion': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local',
                },
            ),
            'fecha_retorno': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local',
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fecha_devolucion'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']
        self.fields['fecha_retorno'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']
