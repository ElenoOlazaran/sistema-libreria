from django.db import models


class Inventario(models.Model):

    id_inventario = models.BigAutoField(
        primary_key=True
    )

    libro = models.OneToOneField(
        'catalogo.Libro',
        on_delete=models.PROTECT,
        db_column='id_libro',
        related_name='inventario'
    )

    cantidad_disponible = models.PositiveIntegerField()

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        db_table = 'inventario'
        verbose_name = 'Inventario'
        verbose_name_plural = 'Inventarios'

        constraints = [
            models.CheckConstraint(
                condition=models.Q(cantidad_disponible__gte=0),
                name='ck_inventario_cantidad_no_negativa'
            )
        ]

    def __str__(self):
        return f"{self.libro.titulo} - {self.cantidad_disponible} unidades"