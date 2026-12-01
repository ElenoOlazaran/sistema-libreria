from django.contrib import admin
from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):

    list_display = (
        'id_cliente',
        'nombre',
        'apellido',
        'correo',
        'telefono',
        'id_usuario',
    )

    search_fields = (
        'nombre',
        'apellido',
        'correo',
    )

    list_per_page = 20