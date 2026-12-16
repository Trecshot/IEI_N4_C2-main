from typing import Any

from django.contrib.auth.hashers import identify_hasher, make_password
from rest_framework import serializers

from .models import Pais
from .models import Region
from .models import Provincia
from .models import Comuna
from .models import Direccion
from .models import Biblioteca
from .models import Autor
from .models import Genero
from .models import SubGenero
from .models import Editorial
from .models import Idioma
from .models import Edicion
from .models import Libro
from .models import Estado
from .models import Ubicacion
from .models import Inventario
from .models import Usuario
from .models import Prestamo

class PaisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pais
        fields = '__all__'

class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = '__all__'

class ProvinciaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Provincia
        fields = '__all__'

class ComunaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comuna
        fields = '__all__'

class DireccionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Direccion
        fields = '__all__'

class BibliotecaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Biblioteca
        fields = '__all__'

class AutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Autor
        fields = '__all__'

class GeneroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genero
        fields = '__all__'

class SubGeneroSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubGenero
        fields = '__all__'

class EditorialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Editorial
        fields = '__all__'

class IdiomaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Idioma
        fields = '__all__'

class EdicionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Edicion
        fields = '__all__'

class LibroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Libro
        fields = '__all__'

class EstadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estado
        fields = '__all__'

class UbicacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ubicacion
        fields = '__all__'

class InventarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inventario
        fields = '__all__'

def _hash_if_plaintext(raw_value: str) -> str:
    """Hashea la contraseña usando el algoritmo configurado por Django si aún está en texto plano."""
    try:
        identify_hasher(raw_value)
        return raw_value
    except ValueError:
        return make_password(raw_value)


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = '__all__'
        # La contraseña se puede escribir pero nunca se devuelve en el JSON
        extra_kwargs = {'contrasenia': {'write_only': True}}

    def create(self, validated_data: dict[str, Any]) -> Usuario:
        raw_password = validated_data.get('contrasenia')
        if raw_password:
            validated_data['contrasenia'] = _hash_if_plaintext(raw_password)
        return super().create(validated_data)

    def update(self, instance: Usuario, validated_data: dict[str, Any]) -> Usuario:
        raw_password = validated_data.get('contrasenia')
        if raw_password:
            validated_data['contrasenia'] = _hash_if_plaintext(raw_password)
        elif 'contrasenia' in validated_data and raw_password in (None, ''):
            validated_data.pop('contrasenia')
        return super().update(instance, validated_data)

class PrestamoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prestamo
        fields = '__all__'