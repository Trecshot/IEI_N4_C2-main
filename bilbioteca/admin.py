from django.contrib import admin
from .models import (
    Pais, Region, Provincia, Comuna, Direccion, Biblioteca,
    Autor, Genero, SubGenero, Editorial, Idioma, Edicion,
    Libro, Estado, Ubicacion, Inventario, Usuario, Prestamo
)

admin.site.site_header = "Biblioteca Digital"
admin.site.site_title = "Biblioteca Digital"
admin.site.index_title = "Panel de Administración"


class BaseBibliotecaAdmin(admin.ModelAdmin):
    """Hace opcionales en el Admin todos los campos que permiten NULL (ej: fecha_defuncion)."""

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        for name, field in form.base_fields.items():
            try:
                model_field = self.model._meta.get_field(name)
                if getattr(model_field, 'null', False):
                    field.required = False
            except Exception:
                pass
        return form


# Registro de modelos en el panel de administración (Cumplimiento Subcriterio 2.2)
for model in (
    Pais, Region, Provincia, Comuna, Direccion, Biblioteca,
    Autor, Genero, SubGenero, Editorial, Idioma, Edicion,
    Libro, Estado, Ubicacion, Inventario, Usuario, Prestamo,
):
    admin.site.register(model, BaseBibliotecaAdmin)
