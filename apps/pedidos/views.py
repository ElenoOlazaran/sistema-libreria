from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from apps.catalogo.models import Libro
from .carrito import Carrito
from apps.cuentas.forms import ClienteInvitadoForm
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.cuentas.models import Cliente
from apps.inventario.models import Inventario
from .models import Pedido, EstadoPedido, DetallePedido

import uuid

from .forms import ConsultarPedidoForm


@require_POST
def agregar_carrito(request, id_libro):
    carrito = Carrito(request)
    libro = get_object_or_404(Libro, id_libro=id_libro)

    resultado = carrito.agregar(libro)

    if resultado:
        messages.success(
            request,
            f'"{libro.titulo}" se agregó al carrito.'
        )
    else:
        messages.error(
            request,
            f'No puedes agregar más unidades de "{libro.titulo}". '
            'Verifica las existencias disponibles.'
        )

    return redirect('catalogo:catalogo')


def ver_carrito(request):

    carrito = Carrito(request)

    items = carrito.obtener_libros()

    total = carrito.obtener_total()

    contexto = {
        'items': items,
        'total': total
    }

    return render(request, 'pedidos/carrito.html', contexto)


@require_POST
def eliminar_carrito(request, id_libro):
    carrito = Carrito(request)
    libro = get_object_or_404(Libro, id_libro=id_libro)
    carrito.eliminar(libro)
    messages.success(request, 'Libro eliminado del carrito.')
    return redirect('ver_carrito')


@require_POST
def actualizar_carrito(request, id_libro):
    carrito = Carrito(request)
    libro = get_object_or_404(Libro, id_libro=id_libro)

    try:
        cantidad = int(request.POST.get('cantidad', 1))
    except (ValueError, TypeError):
        messages.error(request, 'Ingresa una cantidad válida.')
        return redirect('ver_carrito')

    resultado = carrito.actualizar_cantidad(libro, cantidad)

    if resultado:
        messages.success(request, 'Cantidad actualizada correctamente.')
    else:
        messages.error(
            request,
            'No se pudo actualizar la cantidad. '
            'Verifica que sea mayor que cero y que no supere las existencias disponibles.'
        )

    return redirect('ver_carrito')





def finalizar_compra(request):
    carrito = Carrito(request)
    items = carrito.obtener_libros()
    total = carrito.obtener_total()

    if not items:
        messages.error(request, 'Tu carrito está vacío.')
        return redirect('ver_carrito')

    if request.method == 'POST':
        formulario = ClienteInvitadoForm(request.POST)

        if formulario.is_valid():
            datos = formulario.cleaned_data

            try:
                with transaction.atomic():

                    # 1. Verificar nuevamente las existencias
                    for item in items:
                        inventario = Inventario.objects.select_for_update().filter(
                            libro=item['libro']
                        ).first()

                        if inventario is None:
                            messages.error(
                                request,
                                f'El libro "{item["libro"].titulo}" '
                                'no tiene inventario registrado.'
                            )
                            return redirect('ver_carrito')

                        if item['cantidad'] > inventario.cantidad_disponible:
                            messages.error(
                                request,
                                f'No hay suficientes unidades de '
                                f'"{item["libro"].titulo}". '
                                f'Existencias disponibles: '
                                f'{inventario.cantidad_disponible}.'
                            )
                            return redirect('ver_carrito')

                    # 2. Registrar o recuperar al cliente
                    cliente, creado = Cliente.objects.get_or_create(
                        correo=datos['correo'],
                        defaults={
                            'nombre': datos['nombre'],
                            'apellido': datos['apellido'],
                            'telefono': datos['telefono']
                        }
                    )

                    # 3. Actualizar los datos del cliente
                    cliente.nombre = datos['nombre']
                    cliente.apellido = datos['apellido']
                    cliente.telefono = datos['telefono']
                    cliente.save()

                    # 4. Obtener el estado inicial
                    estado = EstadoPedido.objects.get(
                        descripcion='Pendiente'
                    )

                    # 5. Generar el número del pedido
                    numero_pedido = f"PED-{uuid.uuid4().hex[:20].upper()}"

                    # 6. Crear el pedido
                    pedido = Pedido.objects.create(
                        cliente=cliente,
                        estado=estado,
                        numero_pedido=numero_pedido,
                        fecha_limite_recogida=(
                            timezone.now() + timedelta(days=5)
                        ),
                        total=total
                    )

                    # 7. Crear los detalles del pedido
                    for item in items:
                        DetallePedido.objects.create(
                            pedido=pedido,
                            libro=item['libro'],
                            cantidad=item['cantidad'],
                            precio_unitario=item['precio'],
                            subtotal=item['subtotal']
                        )

                # 8. Vaciar el carrito después de guardar el pedido
                carrito.limpiar()

                #9. Mostrar la pagina confirmacion
                request.session['ultimo_pedido_confirmado'] = numero_pedido

                #10. Redirigir a la pagina de la confirmacion
                return redirect('confirmacion_pedido')

            except EstadoPedido.DoesNotExist:
                messages.error(
                    request,
                    'No se encontró el estado inicial Pendiente.'
                )
                return redirect('ver_carrito')

    else:
        formulario = ClienteInvitadoForm()

    contexto = {
        'formulario': formulario,
        'items': items,
        'total': total
    }

    return render(
        request,
        'pedidos/finalizar_compra.html',
        contexto
    )




def consultar_pedido(request):

    pedido = None

    formulario = ConsultarPedidoForm(request.POST or None)

    if request.method == 'POST' and formulario.is_valid():

        numero_pedido = formulario.cleaned_data['numero_pedido']
        correo = formulario.cleaned_data['correo']

        pedido = Pedido.objects.select_related(
            'cliente',
            'estado'
        ).prefetch_related(
            'detalles__libro'
        ).filter(
            numero_pedido=numero_pedido,
            cliente__correo__iexact=correo
        ).first()

        if pedido is None:
            messages.error(
                request,
                'No se encontró ningún pedido con esos datos.'
            )

    contexto = {
        'formulario': formulario,
        'pedido': pedido
    }

    return render(
        request,
        'pedidos/consultar_pedido.html',
        contexto
    )


def confirmacion_pedido(request):
    numero_pedido = request.session.get('ultimo_pedido_confirmado')

    if not numero_pedido:
        messages.error(
            request,
            'No hay un pedido reciente para mostrar.'
        )
        return redirect('catalogo:catalogo')

    pedido = get_object_or_404(
        Pedido.objects.select_related(
            'cliente', 'estado'
        ).prefetch_related(
            'detalles__libro'
        ),
        numero_pedido=numero_pedido
    )

    return render(
        request,
        'pedidos/confirmacion_pedido.html',
        {'pedido': pedido}
    )