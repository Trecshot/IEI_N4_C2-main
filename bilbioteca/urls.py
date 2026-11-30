from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AutorCreateView,
    AutorDeleteView,
    AutorDetailView,
    AutorListView,
    AutorUpdateView,
    AutorViewSet,
    BibliotecaCreateView,
    BibliotecaDeleteView,
    BibliotecaDetailView,
    BibliotecaListView,
    BibliotecaLoginView,
    BibliotecaLogoutView,
    BibliotecaUpdateView,
    BibliotecaViewSet,
    ComunaCreateView,
    ComunaDeleteView,
    ComunaDetailView,
    ComunaListView,
    ComunaUpdateView,
    ComunaViewSet,
    DireccionCreateView,
    DireccionDeleteView,
    DireccionDetailView,
    DireccionListView,
    DireccionUpdateView,
    DireccionViewSet,
    EdicionCreateView,
    EdicionDeleteView,
    EdicionDetailView,
    EdicionListView,
    EdicionUpdateView,
    EdicionViewSet,
    EditorialCreateView,
    EditorialDeleteView,
    EditorialDetailView,
    EditorialListView,
    EditorialUpdateView,
    EditorialViewSet,
    EstadoCreateView,
    EstadoDeleteView,
    EstadoDetailView,
    EstadoListView,
    EstadoUpdateView,
    EstadoViewSet,
    GeneroCreateView,
    GeneroDeleteView,
    GeneroDetailView,
    GeneroListView,
    GeneroUpdateView,
    GeneroViewSet,
    IdiomaCreateView,
    IdiomaDeleteView,
    IdiomaDetailView,
    IdiomaListView,
    IdiomaUpdateView,
    IdiomaViewSet,
    InicioView,
    InventarioCreateView,
    InventarioDeleteView,
    InventarioDetailView,
    InventarioListView,
    InventarioUpdateView,
    InventarioViewSet,
    LibroCreateView,
    LibroDeleteView,
    LibroDetailView,
    LibroListView,
    LibroUpdateView,
    LibroViewSet,
    PaisCreateView,
    PaisDeleteView,
    PaisDetailView,
    PaisListView,
    PaisUpdateView,
    PaisViewSet,
    PrestamoCreateView,
    PrestamoDeleteView,
    PrestamoDetailView,
    PrestamoListView,
    PrestamoUpdateView,
    PrestamoViewSet,
    ProvinciaCreateView,
    ProvinciaDeleteView,
    ProvinciaDetailView,
    ProvinciaListView,
    ProvinciaUpdateView,
    ProvinciaViewSet,
    RegionCreateView,
    RegionDeleteView,
    RegionDetailView,
    RegionListView,
    RegionUpdateView,
    RegionViewSet,
    SubGeneroCreateView,
    SubGeneroDeleteView,
    SubGeneroDetailView,
    SubGeneroListView,
    SubGeneroUpdateView,
    SubGeneroViewSet,
    UbicacionCreateView,
    UbicacionDeleteView,
    UbicacionDetailView,
    UbicacionListView,
    UbicacionUpdateView,
    UbicacionViewSet,
    UsuarioCreateView,
    UsuarioDeleteView,
    UsuarioDetailView,
    UsuarioListView,
    UsuarioUpdateView,
    UsuarioViewSet,
)

# ============================================================================
# ROUTER API REST (DRF)
# ============================================================================

router = DefaultRouter()
router.register(r'paises', PaisViewSet, basename='api-pais')
router.register(r'regiones', RegionViewSet, basename='api-region')
router.register(r'provincias', ProvinciaViewSet, basename='api-provincia')
router.register(r'comunas', ComunaViewSet, basename='api-comuna')
router.register(r'direcciones', DireccionViewSet, basename='api-direccion')
router.register(r'bibliotecas', BibliotecaViewSet, basename='api-biblioteca')
router.register(r'autores', AutorViewSet, basename='api-autor')
router.register(r'generos', GeneroViewSet, basename='api-genero')
router.register(r'subgeneros', SubGeneroViewSet, basename='api-subgenero')
router.register(r'editoriales', EditorialViewSet, basename='api-editorial')
router.register(r'idiomas', IdiomaViewSet, basename='api-idioma')
router.register(r'ediciones', EdicionViewSet, basename='api-edicion')
router.register(r'libros', LibroViewSet, basename='api-libro')
router.register(r'estados', EstadoViewSet, basename='api-estado')
router.register(r'ubicaciones', UbicacionViewSet, basename='api-ubicacion')
router.register(r'inventarios', InventarioViewSet, basename='api-inventario')
router.register(r'usuarios', UsuarioViewSet, basename='api-usuario')
router.register(r'prestamos', PrestamoViewSet, basename='api-prestamo')

api_urlpatterns = [
    path('', include(router.urls)),
]


# ============================================================================
# RUTAS WEB CRUD (CBV NATIVAS DE DJANGO)
# ============================================================================

def _crud_urls(route_prefix, name_prefix, list_v, detail_v, create_v, update_v, delete_v):
    return [
        path(f'{route_prefix}/', list_v.as_view(), name=f'{name_prefix}_list'),
        path(f'{route_prefix}/crear/', create_v.as_view(), name=f'{name_prefix}_create'),
        path(f'{route_prefix}/<int:pk>/', detail_v.as_view(), name=f'{name_prefix}_detail'),
        path(f'{route_prefix}/<int:pk>/editar/', update_v.as_view(), name=f'{name_prefix}_update'),
        path(f'{route_prefix}/<int:pk>/eliminar/', delete_v.as_view(), name=f'{name_prefix}_delete'),
    ]


urlpatterns = [
    # Vista pública de bienvenida y autenticación
    path('', InicioView.as_view(), name='inicio'),
    path('login/', BibliotecaLoginView.as_view(), name='login'),
    path('logout/', BibliotecaLogoutView.as_view(), name='logout'),

    # CRUD web para las 18 entidades
    *_crud_urls('paises', 'pais', PaisListView, PaisDetailView, PaisCreateView, PaisUpdateView, PaisDeleteView),
    *_crud_urls('regiones', 'region', RegionListView, RegionDetailView, RegionCreateView, RegionUpdateView, RegionDeleteView),
    *_crud_urls('provincias', 'provincia', ProvinciaListView, ProvinciaDetailView, ProvinciaCreateView, ProvinciaUpdateView, ProvinciaDeleteView),
    *_crud_urls('comunas', 'comuna', ComunaListView, ComunaDetailView, ComunaCreateView, ComunaUpdateView, ComunaDeleteView),
    *_crud_urls('direcciones', 'direccion', DireccionListView, DireccionDetailView, DireccionCreateView, DireccionUpdateView, DireccionDeleteView),
    *_crud_urls('bibliotecas', 'biblioteca', BibliotecaListView, BibliotecaDetailView, BibliotecaCreateView, BibliotecaUpdateView, BibliotecaDeleteView),
    *_crud_urls('autores', 'autor', AutorListView, AutorDetailView, AutorCreateView, AutorUpdateView, AutorDeleteView),
    *_crud_urls('generos', 'genero', GeneroListView, GeneroDetailView, GeneroCreateView, GeneroUpdateView, GeneroDeleteView),
    *_crud_urls('subgeneros', 'subgenero', SubGeneroListView, SubGeneroDetailView, SubGeneroCreateView, SubGeneroUpdateView, SubGeneroDeleteView),
    *_crud_urls('editoriales', 'editorial', EditorialListView, EditorialDetailView, EditorialCreateView, EditorialUpdateView, EditorialDeleteView),
    *_crud_urls('idiomas', 'idioma', IdiomaListView, IdiomaDetailView, IdiomaCreateView, IdiomaUpdateView, IdiomaDeleteView),
    *_crud_urls('ediciones', 'edicion', EdicionListView, EdicionDetailView, EdicionCreateView, EdicionUpdateView, EdicionDeleteView),
    *_crud_urls('libros', 'libro', LibroListView, LibroDetailView, LibroCreateView, LibroUpdateView, LibroDeleteView),
    *_crud_urls('estados', 'estado', EstadoListView, EstadoDetailView, EstadoCreateView, EstadoUpdateView, EstadoDeleteView),
    *_crud_urls('ubicaciones', 'ubicacion', UbicacionListView, UbicacionDetailView, UbicacionCreateView, UbicacionUpdateView, UbicacionDeleteView),
    *_crud_urls('inventarios', 'inventario', InventarioListView, InventarioDetailView, InventarioCreateView, InventarioUpdateView, InventarioDeleteView),
    *_crud_urls('usuarios', 'usuario', UsuarioListView, UsuarioDetailView, UsuarioCreateView, UsuarioUpdateView, UsuarioDeleteView),
    *_crud_urls('prestamos', 'prestamo', PrestamoListView, PrestamoDetailView, PrestamoCreateView, PrestamoUpdateView, PrestamoDeleteView),
]
