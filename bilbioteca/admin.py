from typing import Any

from django.contrib import admin
from django.core.exceptions import FieldDoesNotExist
from django.forms import ModelForm
from django.http import HttpRequest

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

admin.site.site_header = 'Biblioteca Digital'
admin.site.site_title = 'Biblioteca Digital'
admin.site.index_title = 'Panel de Administración'


class BaseBibliotecaAdmin(admin.ModelAdmin):
    """Hace opcionales en el Admin todos los campos que permiten NULL (ej: fecha_defuncion)."""

    def get_form(
        self,
        request: HttpRequest,
        obj: Any = None,
        change: bool = False,
        **kwargs: Any,
    ) -> type[ModelForm]:
        form = super().get_form(request, obj, change=change, **kwargs)
        for name, field in form.base_fields.items():
            try:
                model_field = self.model._meta.get_field(name)
            except FieldDoesNotExist:
                continue
            if getattr(model_field, 'null', False):
                field.required = False
        return form


for model in (
    Pais,
    Region,
    Provincia,
    Comuna,
    Direccion,
    Biblioteca,
    Autor,
    Genero,
    SubGenero,
    Editorial,
    Idioma,
    Edicion,
    Libro,
    Estado,
    Ubicacion,
    Inventario,
    Usuario,
    Prestamo,
):
    admin.site.register(model, BaseBibliotecaAdmin)
