from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)
from rest_framework import viewsets

from .context_processors import get_user_role
from .forms import (
    AutorForm,
    BibliotecaForm,
    BibliotecaLoginForm,
    ComunaForm,
    DireccionForm,
    EdicionForm,
    EditorialForm,
    EstadoForm,
    GeneroForm,
    IdiomaForm,
    InventarioForm,
    LibroForm,
    PaisForm,
    PrestamoForm,
    ProvinciaForm,
    RegionForm,
    SubGeneroForm,
    UbicacionForm,
    UsuarioForm,
)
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
from .serializer import (
    AutorSerializer,
    BibliotecaSerializer,
    ComunaSerializer,
    DireccionSerializer,
    EdicionSerializer,
    EditorialSerializer,
    EstadoSerializer,
    GeneroSerializer,
    IdiomaSerializer,
    InventarioSerializer,
    LibroSerializer,
    PaisSerializer,
    PrestamoSerializer,
    ProvinciaSerializer,
    RegionSerializer,
    SubGeneroSerializer,
    UbicacionSerializer,
    UsuarioSerializer,
)


# ============================================================================
# VISTA PÚBLICA DE BIENVENIDA
# ============================================================================

class InicioView(TemplateView):
    template_name = 'inicio.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['stats'] = {
            'libros': Libro.objects.count(),
            'autores': Autor.objects.count(),
            'usuarios': Usuario.objects.count(),
            'prestamos': Prestamo.objects.count(),
            'bibliotecas': Biblioteca.objects.count(),
            'inventarios': Inventario.objects.count(),
            'paises': Pais.objects.count(),
            'regiones': Region.objects.count(),
            'provincias': Provincia.objects.count(),
            'comunas': Comuna.objects.count(),
            'generos': Genero.objects.count(),
            'subgeneros': SubGenero.objects.count(),
            'editoriales': Editorial.objects.count(),
            'idiomas': Idioma.objects.count(),
            'ediciones': Edicion.objects.count(),
            'direcciones': Direccion.objects.count(),
            'estados': Estado.objects.count(),
            'ubicaciones': Ubicacion.objects.count(),
        }
        return context


# ============================================================================
# AUTENTICACIÓN (LOGIN / LOGOUT POR ROL)
# ============================================================================

class BibliotecaLoginView(LoginView):
    template_name = 'registration/login.html'
    authentication_form = BibliotecaLoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        role_label = dict(BibliotecaLoginForm.ROL_CHOICES).get(form.cleaned_data.get('rol'), '')
        messages.success(self.request, f'Bienvenido, {self.request.user.username} ({role_label.split(" (")[0]}).')
        return response


class BibliotecaLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.success(request, 'Has cerrado sesión correctamente.')
        return super().dispatch(request, *args, **kwargs)


# ============================================================================
# MIXINS BASE PARA VISTAS CRUD (CBV) CON CONTROL DE ACCESO POR ROL
# ============================================================================

CATALOG_READONLY_PREFIXES = {
    'libro',
    'autor',
    'genero',
    'subgenero',
    'editorial',
    'idioma',
    'edicion',
    'biblioteca',
}


def _format_field_value(obj, field_name):
    value = getattr(obj, field_name, None)
    if field_name == 'contrasenia':
        return '••••••••' if value else '—'
    if isinstance(value, bool):
        return 'Sí' if value else 'No'
    if value is None or value == '':
        return '—'
    return value


class CrudContextMixin:
    entity_name = ''
    entity_plural = ''
    url_prefix = ''
    list_columns = []
    search_fields = []

    def get_list_url_name(self):
        return f'{self.url_prefix}_list'

    def get_detail_url_name(self):
        return f'{self.url_prefix}_detail'

    def get_create_url_name(self):
        return f'{self.url_prefix}_create'

    def get_update_url_name(self):
        return f'{self.url_prefix}_update'

    def get_delete_url_name(self):
        return f'{self.url_prefix}_delete'

    def get_base_crud_context(self):
        return {
            'entity_name': self.entity_name,
            'entity_plural': self.entity_plural,
            'url_prefix': self.url_prefix,
            'list_url_name': self.get_list_url_name(),
            'detail_url_name': self.get_detail_url_name(),
            'create_url_name': self.get_create_url_name(),
            'update_url_name': self.get_update_url_name(),
            'delete_url_name': self.get_delete_url_name(),
        }

    def extract_detail_fields(self, obj):
        fields_data = []
        for field in obj._meta.fields:
            label = field.verbose_name.capitalize() if field.verbose_name else field.name
            fields_data.append({
                'name': field.name,
                'label': label,
                'value': _format_field_value(obj, field.name),
                'is_bool': isinstance(getattr(obj, field.name, None), bool),
                'raw_bool': bool(getattr(obj, field.name, False)),
            })
        return fields_data


class BaseCrudListView(LoginRequiredMixin, CrudContextMixin, ListView):
    template_name = 'crud/list.html'
    paginate_by = 25

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            role = get_user_role(request.user)
            if role == 'lector' and self.url_prefix not in CATALOG_READONLY_PREFIXES:
                messages.warning(request, 'No tienes permisos para acceder a esa sección interna.')
                return redirect('inicio')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        qs = super().get_queryset().order_by('pk')
        q = self.request.GET.get('q', '').strip()
        if q and self.search_fields:
            query = Q()
            for field_lookup in self.search_fields:
                query |= Q(**{f'{field_lookup}__icontains': q})
            qs = qs.filter(query)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_base_crud_context())
        context['columns'] = [label for _, label in self.list_columns]
        context['search_query'] = self.request.GET.get('q', '').strip()
        context['has_search'] = bool(self.search_fields)
        rows = []
        for obj in context['object_list']:
            cells = []
            for field_name, _ in self.list_columns:
                raw = getattr(obj, field_name, None)
                cells.append({
                    'value': _format_field_value(obj, field_name),
                    'is_bool': isinstance(raw, bool),
                    'raw_bool': bool(raw),
                })
            rows.append({'obj': obj, 'cells': cells})
        context['rows'] = rows
        return context


class BaseCrudDetailView(LoginRequiredMixin, CrudContextMixin, DetailView):
    template_name = 'crud/detail.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            role = get_user_role(request.user)
            if role == 'lector' and self.url_prefix not in CATALOG_READONLY_PREFIXES:
                messages.warning(request, 'No tienes permisos para ver esa sección interna.')
                return redirect('inicio')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_base_crud_context())
        context['detail_fields'] = self.extract_detail_fields(self.object)
        return context


class ManagerRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            role = get_user_role(request.user)
            if role not in ('admin', 'bibliotecario'):
                messages.error(request, 'Solo el personal autorizado puede crear, editar o eliminar registros.')
                return redirect('inicio')
        return super().dispatch(request, *args, **kwargs)


class BaseCrudCreateView(ManagerRequiredMixin, CrudContextMixin, CreateView):
    template_name = 'crud/form.html'

    def get_success_url(self):
        return reverse_lazy(self.get_list_url_name())

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'{self.entity_name} creado correctamente.')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_base_crud_context())
        context['action'] = 'Crear'
        return context


class BaseCrudUpdateView(ManagerRequiredMixin, CrudContextMixin, UpdateView):
    template_name = 'crud/form.html'

    def get_success_url(self):
        return reverse_lazy(self.get_list_url_name())

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'{self.entity_name} actualizado correctamente.')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_base_crud_context())
        context['action'] = 'Editar'
        return context


class BaseCrudDeleteView(ManagerRequiredMixin, CrudContextMixin, DeleteView):
    template_name = 'crud/confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy(self.get_list_url_name())

    def form_valid(self, form):
        messages.success(self.request, f'{self.entity_name} eliminado correctamente.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_base_crud_context())
        context['detail_fields'] = self.extract_detail_fields(self.object)
        return context


# ============================================================================
# VISTAS CRUD (CBV) PARA TODAS LAS ENTIDADES DEL MODELO
# ============================================================================

# --- 1. País ---
class PaisMixin:
    model = Pais
    entity_name = 'País'
    entity_plural = 'Países'
    url_prefix = 'pais'
    list_columns = [('id', 'ID'), ('nombre', 'País'), ('nacionalidad', 'Nacionalidad'), ('iso_2', 'ISO 2'), ('iso_3', 'ISO 3'), ('habilitado', 'Habilitado')]
    search_fields = ['nombre', 'nacionalidad', 'iso_2', 'iso_3']

class PaisListView(PaisMixin, BaseCrudListView): pass
class PaisDetailView(PaisMixin, BaseCrudDetailView): pass
class PaisCreateView(PaisMixin, BaseCrudCreateView): form_class = PaisForm
class PaisUpdateView(PaisMixin, BaseCrudUpdateView): form_class = PaisForm
class PaisDeleteView(PaisMixin, BaseCrudDeleteView): pass


# --- 2. Región ---
class RegionMixin:
    model = Region
    entity_name = 'Región'
    entity_plural = 'Regiones'
    url_prefix = 'region'
    list_columns = [('id', 'ID'), ('codigo', 'Código'), ('region', 'Región'), ('habilitado', 'Habilitado')]
    search_fields = ['codigo', 'region']

class RegionListView(RegionMixin, BaseCrudListView): pass
class RegionDetailView(RegionMixin, BaseCrudDetailView): pass
class RegionCreateView(RegionMixin, BaseCrudCreateView): form_class = RegionForm
class RegionUpdateView(RegionMixin, BaseCrudUpdateView): form_class = RegionForm
class RegionDeleteView(RegionMixin, BaseCrudDeleteView): pass


# --- 3. Provincia ---
class ProvinciaMixin:
    model = Provincia
    entity_name = 'Provincia'
    entity_plural = 'Provincias'
    url_prefix = 'provincia'
    list_columns = [('id', 'ID'), ('codigo', 'Código'), ('provincia', 'Provincia'), ('region', 'Región'), ('habilitado', 'Habilitado')]
    search_fields = ['codigo', 'provincia', 'region__region']

class ProvinciaListView(ProvinciaMixin, BaseCrudListView): pass
class ProvinciaDetailView(ProvinciaMixin, BaseCrudDetailView): pass
class ProvinciaCreateView(ProvinciaMixin, BaseCrudCreateView): form_class = ProvinciaForm
class ProvinciaUpdateView(ProvinciaMixin, BaseCrudUpdateView): form_class = ProvinciaForm
class ProvinciaDeleteView(ProvinciaMixin, BaseCrudDeleteView): pass


# --- 4. Comuna ---
class ComunaMixin:
    model = Comuna
    entity_name = 'Comuna'
    entity_plural = 'Comunas'
    url_prefix = 'comuna'
    list_columns = [('id', 'ID'), ('codigo', 'Código'), ('comuna', 'Comuna'), ('provincia', 'Provincia'), ('habilitado', 'Habilitado')]
    search_fields = ['codigo', 'comuna', 'provincia__provincia']

class ComunaListView(ComunaMixin, BaseCrudListView): pass
class ComunaDetailView(ComunaMixin, BaseCrudDetailView): pass
class ComunaCreateView(ComunaMixin, BaseCrudCreateView): form_class = ComunaForm
class ComunaUpdateView(ComunaMixin, BaseCrudUpdateView): form_class = ComunaForm
class ComunaDeleteView(ComunaMixin, BaseCrudDeleteView): pass


# --- 5. Dirección ---
class DireccionMixin:
    model = Direccion
    entity_name = 'Dirección'
    entity_plural = 'Direcciones'
    url_prefix = 'direccion'
    list_columns = [('id', 'ID'), ('calle', 'Calle'), ('numero', 'Número'), ('departamento', 'Dpto/Oficina'), ('comuna', 'Comuna'), ('habilitado', 'Habilitado')]
    search_fields = ['calle', 'numero', 'comuna__comuna']

class DireccionListView(DireccionMixin, BaseCrudListView): pass
class DireccionDetailView(DireccionMixin, BaseCrudDetailView): pass
class DireccionCreateView(DireccionMixin, BaseCrudCreateView): form_class = DireccionForm
class DireccionUpdateView(DireccionMixin, BaseCrudUpdateView): form_class = DireccionForm
class DireccionDeleteView(DireccionMixin, BaseCrudDeleteView): pass


# --- 6. Biblioteca ---
class BibliotecaMixin:
    model = Biblioteca
    entity_name = 'Biblioteca'
    entity_plural = 'Bibliotecas'
    url_prefix = 'biblioteca'
    list_columns = [('id', 'ID'), ('nombre', 'Nombre'), ('correo', 'Email'), ('telefono', 'Teléfono'), ('direccion', 'Dirección'), ('habilitado', 'Habilitado')]
    search_fields = ['nombre', 'correo', 'telefono']

class BibliotecaListView(BibliotecaMixin, BaseCrudListView): pass
class BibliotecaDetailView(BibliotecaMixin, BaseCrudDetailView): pass
class BibliotecaCreateView(BibliotecaMixin, BaseCrudCreateView): form_class = BibliotecaForm
class BibliotecaUpdateView(BibliotecaMixin, BaseCrudUpdateView): form_class = BibliotecaForm
class BibliotecaDeleteView(BibliotecaMixin, BaseCrudDeleteView): pass


# --- 7. Autor ---
class AutorMixin:
    model = Autor
    entity_name = 'Autor'
    entity_plural = 'Autores'
    url_prefix = 'autor'
    list_columns = [('id', 'ID'), ('nombre', 'Nombre'), ('pseudonimo', 'Pseudónimo'), ('nacionalidad', 'Nacionalidad'), ('fecha_nacimiento', 'Nacimiento'), ('habilitado', 'Habilitado')]
    search_fields = ['nombre', 'pseudonimo', 'nacionalidad__nombre']

class AutorListView(AutorMixin, BaseCrudListView): pass
class AutorDetailView(AutorMixin, BaseCrudDetailView): pass
class AutorCreateView(AutorMixin, BaseCrudCreateView): form_class = AutorForm
class AutorUpdateView(AutorMixin, BaseCrudUpdateView): form_class = AutorForm
class AutorDeleteView(AutorMixin, BaseCrudDeleteView): pass


# --- 8. Género ---
class GeneroMixin:
    model = Genero
    entity_name = 'Género'
    entity_plural = 'Géneros Literarios'
    url_prefix = 'genero'
    list_columns = [('id', 'ID'), ('genero', 'Género'), ('descripcion', 'Descripción'), ('habilitado', 'Habilitado')]
    search_fields = ['genero', 'descripcion']

class GeneroListView(GeneroMixin, BaseCrudListView): pass
class GeneroDetailView(GeneroMixin, BaseCrudDetailView): pass
class GeneroCreateView(GeneroMixin, BaseCrudCreateView): form_class = GeneroForm
class GeneroUpdateView(GeneroMixin, BaseCrudUpdateView): form_class = GeneroForm
class GeneroDeleteView(GeneroMixin, BaseCrudDeleteView): pass


# --- 9. SubGénero ---
class SubGeneroMixin:
    model = SubGenero
    entity_name = 'Subgénero'
    entity_plural = 'Subgéneros Literarios'
    url_prefix = 'subgenero'
    list_columns = [('id', 'ID'), ('subgenero', 'Subgénero'), ('genero', 'Género'), ('descripcion', 'Descripción'), ('habilitado', 'Habilitado')]
    search_fields = ['subgenero', 'descripcion', 'genero__genero']

class SubGeneroListView(SubGeneroMixin, BaseCrudListView): pass
class SubGeneroDetailView(SubGeneroMixin, BaseCrudDetailView): pass
class SubGeneroCreateView(SubGeneroMixin, BaseCrudCreateView): form_class = SubGeneroForm
class SubGeneroUpdateView(SubGeneroMixin, BaseCrudUpdateView): form_class = SubGeneroForm
class SubGeneroDeleteView(SubGeneroMixin, BaseCrudDeleteView): pass


# --- 10. Editorial ---
class EditorialMixin:
    model = Editorial
    entity_name = 'Editorial'
    entity_plural = 'Editoriales'
    url_prefix = 'editorial'
    list_columns = [('id', 'ID'), ('nombre', 'Nombre'), ('correo', 'Email'), ('telefono', 'Teléfono'), ('web', 'Sitio Web'), ('habilitado', 'Habilitado')]
    search_fields = ['nombre', 'correo']

class EditorialListView(EditorialMixin, BaseCrudListView): pass
class EditorialDetailView(EditorialMixin, BaseCrudDetailView): pass
class EditorialCreateView(EditorialMixin, BaseCrudCreateView): form_class = EditorialForm
class EditorialUpdateView(EditorialMixin, BaseCrudUpdateView): form_class = EditorialForm
class EditorialDeleteView(EditorialMixin, BaseCrudDeleteView): pass


# --- 11. Idioma ---
class IdiomaMixin:
    model = Idioma
    entity_name = 'Idioma'
    entity_plural = 'Idiomas'
    url_prefix = 'idioma'
    list_columns = [('id', 'ID'), ('idioma', 'Idioma'), ('habilitado', 'Habilitado')]
    search_fields = ['idioma']

class IdiomaListView(IdiomaMixin, BaseCrudListView): pass
class IdiomaDetailView(IdiomaMixin, BaseCrudDetailView): pass
class IdiomaCreateView(IdiomaMixin, BaseCrudCreateView): form_class = IdiomaForm
class IdiomaUpdateView(IdiomaMixin, BaseCrudUpdateView): form_class = IdiomaForm
class IdiomaDeleteView(IdiomaMixin, BaseCrudDeleteView): pass


# --- 12. Edición ---
class EdicionMixin:
    model = Edicion
    entity_name = 'Edición'
    entity_plural = 'Ediciones'
    url_prefix = 'edicion'
    list_columns = [('id', 'ID'), ('fecha_edicion', 'Fecha Edición'), ('editorial', 'Editorial'), ('idioma', 'Idioma'), ('habilitado', 'Habilitado')]
    search_fields = ['editorial__nombre', 'idioma__idioma']

class EdicionListView(EdicionMixin, BaseCrudListView): pass
class EdicionDetailView(EdicionMixin, BaseCrudDetailView): pass
class EdicionCreateView(EdicionMixin, BaseCrudCreateView): form_class = EdicionForm
class EdicionUpdateView(EdicionMixin, BaseCrudUpdateView): form_class = EdicionForm
class EdicionDeleteView(EdicionMixin, BaseCrudDeleteView): pass


# --- 13. Libro ---
class LibroMixin:
    model = Libro
    entity_name = 'Libro'
    entity_plural = 'Libros'
    url_prefix = 'libro'
    list_columns = [('id', 'ID'), ('titulo', 'Título'), ('autor', 'Autor'), ('subgenero', 'Subgénero'), ('paginas', 'Páginas'), ('biblioteca', 'Biblioteca'), ('habilitado', 'Habilitado')]
    search_fields = ['titulo', 'autor__nombre', 'subgenero__subgenero']

class LibroListView(LibroMixin, BaseCrudListView): pass
class LibroDetailView(LibroMixin, BaseCrudDetailView): pass
class LibroCreateView(LibroMixin, BaseCrudCreateView): form_class = LibroForm
class LibroUpdateView(LibroMixin, BaseCrudUpdateView): form_class = LibroForm
class LibroDeleteView(LibroMixin, BaseCrudDeleteView): pass


# --- 14. Estado ---
class EstadoMixin:
    model = Estado
    entity_name = 'Estado'
    entity_plural = 'Estados de Ejemplares'
    url_prefix = 'estado'
    list_columns = [('id', 'ID'), ('estado', 'Estado'), ('descripcion', 'Descripción'), ('habilitado', 'Habilitado')]
    search_fields = ['estado', 'descripcion']

class EstadoListView(EstadoMixin, BaseCrudListView): pass
class EstadoDetailView(EstadoMixin, BaseCrudDetailView): pass
class EstadoCreateView(EstadoMixin, BaseCrudCreateView): form_class = EstadoForm
class EstadoUpdateView(EstadoMixin, BaseCrudUpdateView): form_class = EstadoForm
class EstadoDeleteView(EstadoMixin, BaseCrudDeleteView): pass


# --- 15. Ubicación ---
class UbicacionMixin:
    model = Ubicacion
    entity_name = 'Ubicación'
    entity_plural = 'Ubicaciones'
    url_prefix = 'ubicacion'
    list_columns = [('id', 'ID'), ('codigo', 'Código'), ('ubicacion', 'Ubicación'), ('descripcion', 'Descripción'), ('habilitado', 'Habilitado')]
    search_fields = ['codigo', 'ubicacion', 'descripcion']

class UbicacionListView(UbicacionMixin, BaseCrudListView): pass
class UbicacionDetailView(UbicacionMixin, BaseCrudDetailView): pass
class UbicacionCreateView(UbicacionMixin, BaseCrudCreateView): form_class = UbicacionForm
class UbicacionUpdateView(UbicacionMixin, BaseCrudUpdateView): form_class = UbicacionForm
class UbicacionDeleteView(UbicacionMixin, BaseCrudDeleteView): pass


# --- 16. Inventario ---
class InventarioMixin:
    model = Inventario
    entity_name = 'Ejemplar de Inventario'
    entity_plural = 'Inventario'
    url_prefix = 'inventario'
    list_columns = [('id', 'ID'), ('gtin', 'Código Barras'), ('libro', 'Libro'), ('estado', 'Estado'), ('ubicacion', 'Ubicación'), ('habilitado', 'Habilitado')]
    search_fields = ['gtin', 'libro__titulo', 'estado__estado']

class InventarioListView(InventarioMixin, BaseCrudListView): pass
class InventarioDetailView(InventarioMixin, BaseCrudDetailView): pass
class InventarioCreateView(InventarioMixin, BaseCrudCreateView): form_class = InventarioForm
class InventarioUpdateView(InventarioMixin, BaseCrudUpdateView): form_class = InventarioForm
class InventarioDeleteView(InventarioMixin, BaseCrudDeleteView): pass


# --- 17. Usuario ---
class UsuarioMixin:
    model = Usuario
    entity_name = 'Usuario'
    entity_plural = 'Usuarios'
    url_prefix = 'usuario'
    list_columns = [('id', 'ID'), ('nombre', 'Nombre'), ('rut', 'RUT'), ('correo', 'Email'), ('biblioteca', 'Biblioteca'), ('habilitado', 'Habilitado')]
    search_fields = ['nombre', 'rut', 'correo']

class UsuarioListView(UsuarioMixin, BaseCrudListView): pass
class UsuarioDetailView(UsuarioMixin, BaseCrudDetailView): pass
class UsuarioCreateView(UsuarioMixin, BaseCrudCreateView): form_class = UsuarioForm
class UsuarioUpdateView(UsuarioMixin, BaseCrudUpdateView): form_class = UsuarioForm
class UsuarioDeleteView(UsuarioMixin, BaseCrudDeleteView): pass


# --- 18. Préstamo ---
class PrestamoMixin:
    model = Prestamo
    entity_name = 'Préstamo'
    entity_plural = 'Préstamos'
    url_prefix = 'prestamo'
    list_columns = [('id', 'ID'), ('libro', 'Ejemplar'), ('lector', 'Lector'), ('fecha_prestamo', 'Fecha Préstamo'), ('fecha_devolucion', 'Fecha Devolución'), ('fecha_retorno', 'Fecha Retorno')]
    search_fields = ['libro__gtin', 'libro__libro__titulo', 'lector__nombre', 'lector__rut']

class PrestamoListView(PrestamoMixin, BaseCrudListView): pass
class PrestamoDetailView(PrestamoMixin, BaseCrudDetailView): pass
class PrestamoCreateView(PrestamoMixin, BaseCrudCreateView): form_class = PrestamoForm
class PrestamoUpdateView(PrestamoMixin, BaseCrudUpdateView): form_class = PrestamoForm
class PrestamoDeleteView(PrestamoMixin, BaseCrudDeleteView): pass


# ============================================================================
# API REST - DJANGO REST FRAMEWORK (ModelViewSet)
# ============================================================================

# 4.2 Genera sus ModelViewSet para su modelo de datos completo
class PaisViewSet(viewsets.ModelViewSet):
    queryset = Pais.objects.all()
    serializer_class = PaisSerializer

class RegionViewSet(viewsets.ModelViewSet):
    queryset = Region.objects.all()
    serializer_class = RegionSerializer

class ProvinciaViewSet(viewsets.ModelViewSet):
    queryset = Provincia.objects.all()
    serializer_class = ProvinciaSerializer

class ComunaViewSet(viewsets.ModelViewSet):
    queryset = Comuna.objects.all()
    serializer_class = ComunaSerializer

class DireccionViewSet(viewsets.ModelViewSet):
    queryset = Direccion.objects.all()
    serializer_class = DireccionSerializer

class BibliotecaViewSet(viewsets.ModelViewSet):
    queryset = Biblioteca.objects.all()
    serializer_class = BibliotecaSerializer

class AutorViewSet(viewsets.ModelViewSet):
    queryset = Autor.objects.all()
    serializer_class = AutorSerializer

class GeneroViewSet(viewsets.ModelViewSet):
    queryset = Genero.objects.all()
    serializer_class = GeneroSerializer

class SubGeneroViewSet(viewsets.ModelViewSet):
    queryset = SubGenero.objects.all()
    serializer_class = SubGeneroSerializer

class EditorialViewSet(viewsets.ModelViewSet):
    queryset = Editorial.objects.all()
    serializer_class = EditorialSerializer

class IdiomaViewSet(viewsets.ModelViewSet):
    queryset = Idioma.objects.all()
    serializer_class = IdiomaSerializer

class EdicionViewSet(viewsets.ModelViewSet):
    queryset = Edicion.objects.all()
    serializer_class = EdicionSerializer

class LibroViewSet(viewsets.ModelViewSet):
    queryset = Libro.objects.all()
    serializer_class = LibroSerializer

class EstadoViewSet(viewsets.ModelViewSet):
    queryset = Estado.objects.all()
    serializer_class = EstadoSerializer

class UbicacionViewSet(viewsets.ModelViewSet):
    queryset = Ubicacion.objects.all()
    serializer_class = UbicacionSerializer

class InventarioViewSet(viewsets.ModelViewSet):
    queryset = Inventario.objects.all()
    serializer_class = InventarioSerializer

class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer

class PrestamoViewSet(viewsets.ModelViewSet):
    queryset = Prestamo.objects.all()
    serializer_class = PrestamoSerializer
