from django.db import models
from django.conf import settings


class Cliente(models.Model):

    id_cliente = models.BigAutoField(
        primary_key=True
    )

    id_usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='id_usuario',
        related_name='cliente',
        null=True,
        blank=True
    )

    nombre = models.CharField(
        max_length=100
    )

    apellido = models.CharField(
        max_length=100
    )

    correo = models.EmailField(
        max_length=254,
        unique=True
    )

    telefono = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'cliente'
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'

    def __str__(self):
        return f"{self.nombre} {self.apellido}"
