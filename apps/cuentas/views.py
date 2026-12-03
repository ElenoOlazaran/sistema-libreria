from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction

from .models import Cliente
from .forms import RegistroClienteForm

from django.contrib.auth import authenticate, login as auth_login
from .forms import InicioSesionForm

from django.contrib.auth import logout
from django.views.decorators.http import require_POST

from django.db import IntegrityError
from django.db.models import Q


User = get_user_model()



def registro(request):

    if request.user.is_authenticated:
        return redirect('catalogo:catalogo')

    if request.method == 'POST':
        form = RegistroClienteForm(request.POST)

        if form.is_valid():

            correo = form.cleaned_data['correo'].strip().lower()
            contrasena = form.cleaned_data['contrasena']

            try:
                with transaction.atomic():

                    # Comprobar si el correo o username ya existen
                    if User.objects.filter(
                        Q(email__iexact=correo) |
                        Q(username__iexact=correo)
                    ).exists():

                        form.add_error(
                            'correo',
                            'Este correo ya tiene una cuenta registrada.'
                        )

                        return render(
                            request,
                            'cuentas/registro.html',
                            {'form': form}
                        )

                    # Buscar un cliente que haya comprado como invitado
                    cliente = Cliente.objects.filter(
                        correo__iexact=correo
                    ).first()

                    # No permitir vincular una segunda cuenta
                    if cliente and cliente.id_usuario_id is not None:
                        form.add_error(
                            'correo',
                            'Este cliente ya tiene una cuenta vinculada.'
                        )

                        return render(
                            request,
                            'cuentas/registro.html',
                            {'form': form}
                        )

                    # Crear usuario con el sistema seguro de Django
                    usuario = User.objects.create_user(
                        username=correo,
                        email=correo,
                        password=contrasena
                    )

                    if cliente:
                        cliente.id_usuario = usuario
                        cliente.nombre = form.cleaned_data['nombre']
                        cliente.apellido = form.cleaned_data['apellido']
                        cliente.telefono = form.cleaned_data['telefono']
                        cliente.correo = correo
                        cliente.save()

                    else:
                        Cliente.objects.create(
                            id_usuario=usuario,
                            nombre=form.cleaned_data['nombre'],
                            apellido=form.cleaned_data['apellido'],
                            correo=correo,
                            telefono=form.cleaned_data['telefono']
                        )

                messages.success(
                    request,
                    'Tu cuenta se creó correctamente. Ya puedes iniciar sesión.'
                )

                return redirect('cuentas:iniciar_sesion')

            except IntegrityError:
                form.add_error(
                    None,
                    'No fue posible crear la cuenta porque existe un registro duplicado.'
                )

    else:
        form = RegistroClienteForm()

    return render(
        request,
        'cuentas/registro.html',
        {'form': form}
    )




def iniciar_sesion(request):

    if request.user.is_authenticated:
        return redirect('catalogo:catalogo')

    if request.method == 'POST':
        form = InicioSesionForm(request.POST)

        if form.is_valid():
            correo = form.cleaned_data['correo'].strip().lower()
            contrasena = form.cleaned_data['contrasena']

            usuario = authenticate(
                request,
                username=correo,
                password=contrasena
            )

            if usuario is not None and hasattr(usuario, 'cliente'):
                auth_login(request, usuario)

                messages.success(
                    request,
                    'Has iniciado sesión correctamente.'
                )

                return redirect('catalogo:catalogo')

            messages.error(
                request,
                'El correo electrónico o la contraseña son incorrectos.'
            )

    else:
        form = InicioSesionForm()

    return render(
        request,
        'cuentas/iniciar_sesion.html',
        {'form': form}
    )



@require_POST
def cerrar_sesion(request):

    logout(request)

    messages.success(
        request,
        'Has cerrado sesión correctamente.'
    )

    return redirect('catalogo:catalogo')
