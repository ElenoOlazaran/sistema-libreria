
from collections import defaultdict

from django.contrib import admin, messages
from django.db import transaction
from django.utils import timezone

from .models import EstadoPedido, Pedido, DetallePedido
from apps.inventario.models import Inventario


@admin.register(EstadoPedido)
class EstadoPedidoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'descripcion',
    )

    search_fields = (
        'descripcion',
    )


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):

    list_display = (
        'id_pedido',
        'numero_pedido',
        'cliente',
        'estado',
        'fecha_pedido',
        'fecha_limite_recogida',
        'total',
        'fecha_recogida',
    )

    search_fields = (
        'numero_pedido',
        'cliente__nombre',
        'cliente__apellido',
        'cliente__correo',
    )

    list_filter = (
        'estado',
        'fecha_pedido',
    )

    list_per_page = 20

    # Evitar modificaciones manuales de estos campos.
    readonly_fields = (
        'estado',
        'fecha_recogida',
    )

    actions = [
        'marcar_como_entregado',
        'marcar_como_preparado',
        'cancelar_pedido',
        'marcar_como_vencido',
    ]

    @admin.action(description='Marcar pedidos seleccionados como entregados')
    def marcar_como_entregado(self, request, queryset):

        with transaction.atomic():

            pedidos = list(queryset.select_for_update())

            # 1. Comprobar que los pedidos puedan entregarse.
            for pedido in pedidos:
                if pedido.estado.descripcion not in ['Pendiente', 'Preparado']:
                    self.message_user(
                        request,
                        f'El pedido {pedido.numero_pedido} '
                        'no puede entregarse porque su estado actual '
                        f'es {pedido.estado.descripcion}.',
                        level=messages.ERROR
                    )
                    return

            # 2. Obtener los detalles de todos los pedidos.
            detalles = DetallePedido.objects.filter(
                pedido__in=pedidos
            ).select_related('libro')

            cantidades = defaultdict(int)

            for detalle in detalles:
                cantidades[detalle.libro_id] += detalle.cantidad

            # 3. Bloquear los registros de inventario.
            inventarios = Inventario.objects.select_for_update().filter(
                libro_id__in=cantidades.keys()
            )

            inventarios_por_libro = {
                inventario.libro_id: inventario
                for inventario in inventarios
            }

            # 4. Comprobar todas las existencias antes de descontar.
            for id_libro, cantidad in cantidades.items():

                inventario = inventarios_por_libro.get(id_libro)

                if inventario is None:
                    self.message_user(
                        request,
                        'Uno de los libros no tiene inventario registrado.',
                        level=messages.ERROR
                    )
                    return

                if inventario.cantidad_disponible < cantidad:
                    self.message_user(
                        request,
                        f'No hay existencias suficientes de '
                        f'{inventario.libro.titulo}. '
                        f'Disponibles: {inventario.cantidad_disponible}. '
                        f'Requeridas: {cantidad}.',
                        level=messages.ERROR
                    )
                    return

            # 5. Obtener el estado Entregado.
            estado_entregado = EstadoPedido.objects.filter(
                descripcion='Entregado'
            ).first()

            if estado_entregado is None:
                self.message_user(
                    request,
                    'No existe el estado Entregado.',
                    level=messages.ERROR
                )
                return

            # 6. Descontar las existencias.
            for id_libro, cantidad in cantidades.items():

                inventario = inventarios_por_libro[id_libro]
                inventario.cantidad_disponible -= cantidad

                inventario.save(
                    update_fields=[
                        'cantidad_disponible',
                        'fecha_actualizacion'
                    ]
                )

            # 7. Actualizar los pedidos.
            fecha_actual = timezone.now()

            for pedido in pedidos:
                pedido.estado = estado_entregado
                pedido.fecha_recogida = fecha_actual

                pedido.save(
                    update_fields=[
                        'estado',
                        'fecha_recogida'
                    ]
                )

        self.message_user(
            request,
            'Los pedidos fueron entregados y el inventario '
            'se actualizó correctamente.',
            level=messages.SUCCESS
        )


    def cambiar_estado_pedidos(
        self,
        request,
        queryset,
        descripcion_estado,
        estados_permitidos,
        verificar_vencimiento=False
    ):

        estado_nuevo = EstadoPedido.objects.filter(
            descripcion=descripcion_estado
        ).first()

        if estado_nuevo is None:
            self.message_user(
                request,
                f'No existe el estado {descripcion_estado}.',
                level=messages.ERROR
            )
            return

        actualizados = 0
        rechazados = 0
        ahora = timezone.now()

        for pedido in queryset.select_related('estado'):

            if pedido.estado.descripcion not in estados_permitidos:
                rechazados += 1
                continue

            if (
                verificar_vencimiento
                and pedido.fecha_limite_recogida > ahora
            ):
                rechazados += 1
                continue

            pedido.estado = estado_nuevo
            pedido.save(update_fields=['estado'])
            actualizados += 1

        if actualizados:
            self.message_user(
                request,
                f'{actualizados} pedido(s) actualizado(s) a '
                f'{descripcion_estado}.',
                level=messages.SUCCESS
            )

        if rechazados:
            self.message_user(
                request,
                f'{rechazados} pedido(s) no pudieron actualizarse '
                'por sus condiciones actuales.',
                level=messages.WARNING
            )

    @admin.action(description='Marcar pedidos seleccionados como preparados')
    def marcar_como_preparado(self, request, queryset):

        self.cambiar_estado_pedidos(
            request,
            queryset,
            'Preparado',
            ['Pendiente']
        )

    @admin.action(description='Cancelar pedidos seleccionados')
    def cancelar_pedido(self, request, queryset):

        self.cambiar_estado_pedidos(
            request,
            queryset,
            'Cancelado',
            ['Pendiente', 'Preparado']
        )

    @admin.action(description='Marcar pedidos seleccionados como vencidos')
    def marcar_como_vencido(self, request, queryset):

        self.cambiar_estado_pedidos(
            request,
            queryset,
            'Vencido',
            ['Pendiente', 'Preparado'],
            verificar_vencimiento=True
        )

    

@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):

    list_display = (
        'id_det_pedido',
        'pedido',
        'libro',
        'cantidad',
        'precio_unitario',
        'subtotal',
    )

    search_fields = (
        'pedido__numero_pedido',
        'libro__titulo',
    )

    list_per_page = 20
