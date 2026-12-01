from django.contrib import admin
from .models import Libro, Genero, LibroGenero


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):

    list_display = (
        'id_libro',
        'titulo',
        'autor',
        'editorial',
        'isbn',
        'precio',
    )

    search_fields = (
        'titulo',
        'autor',
        'isbn',
    )

    list_per_page = 20


@admin.register(Genero)
class GeneroAdmin(admin.ModelAdmin):

    list_display = (
        'id_genero',
        'nombre',
        'descripcion',
    )

    search_fields = (
        'nombre',
    )

    list_per_page = 20


admin.site.register(LibroGenero)