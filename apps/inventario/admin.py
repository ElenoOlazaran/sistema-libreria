from django.contrib import admin
from .models import Inventario


@admin.register(Inventario)
class InventarioAdmin(admin.ModelAdmin):

    list_display = (
        'id_inventario',
        'libro',
        'cantidad_disponible',
        'fecha_actualizacion',
    )

    search_fields = (
        'libro__titulo',
        'libro__autor',
    )

    list_filter = (
        'fecha_actualizacion',
    )

    list_per_page = 20