from django.db import models

# -----ESTADO_PEDIDO--------
class EstadoPedido(models.Model):

    id = models.BigAutoField(
        primary_key=True
    )

    descripcion = models.CharField(
        max_length=100
    )

    class Meta:
        db_table = 'estado_pedido'
        verbose_name = 'Estado del pedido'
        verbose_name_plural = 'Estados de los pedidos'

    def __str__(self):
        return self.descripcion


# -----PEDIDO--------
#from django.conf import settings
from django.utils import timezone


class Pedido(models.Model):

    id_pedido = models.BigAutoField(
        primary_key=True
    )

    cliente = models.ForeignKey(
        'cuentas.Cliente',
        on_delete=models.PROTECT,
        db_column='id_cliente',
        related_name='pedidos'
    )

    estado = models.ForeignKey(
        EstadoPedido,
        on_delete=models.PROTECT,
        db_column='id_estado',
        related_name='pedidos'
    )

    numero_pedido = models.CharField(
        max_length=30,
        unique=True
    )

    fecha_pedido = models.DateTimeField(
        default=timezone.now
    )

    fecha_limite_recogida = models.DateTimeField()

    total = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    fecha_recogida = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'pedido'
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'

    def __str__(self):
        return self.numero_pedido



 # -----DETALLE_PEDIDO--------
class DetallePedido(models.Model):

    id_det_pedido = models.BigAutoField(
        primary_key=True
    )

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        db_column='id_pedido',
        related_name='detalles'
    )

    libro = models.ForeignKey(
        'catalogo.Libro',
        on_delete=models.PROTECT,
        db_column='id_libro',
        related_name='detalles_pedido'
    )

    cantidad = models.PositiveIntegerField()

    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    class Meta:
        db_table = 'detalle_pedido'
        verbose_name = 'Detalle del pedido'
        verbose_name_plural = 'Detalles de los pedidos'

        constraints = [
            models.UniqueConstraint(
                fields=['pedido', 'libro'],
                name='uq_pedido_libro'
            ),
            models.CheckConstraint(
                condition=models.Q(cantidad__gt=0),
                name='ck_detalle_cantidad_mayor_cero'
            ),
            models.CheckConstraint(
                condition=models.Q(precio_unitario__gte=0),
                name='ck_detalle_precio_no_negativo'
            ),
            models.CheckConstraint(
                condition=models.Q(subtotal__gte=0),
                name='ck_detalle_subtotal_no_negativo'
            ),
        ]

    def __str__(self):
        return f"{self.pedido.numero_pedido} - {self.libro.titulo}"