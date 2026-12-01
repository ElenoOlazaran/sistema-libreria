from django.shortcuts import render
from .models import Libro, Genero
from django.shortcuts import render, get_object_or_404


def inicio(request):

    libros = Libro.objects.select_related('inventario').all()[:8]

    contexto = {
        'libros': libros
    }

    return render(request, 'catalogo/inicio.html', contexto)



def catalogo(request):

    libros = Libro.objects.select_related('inventario').all()

    generos = Genero.objects.all()

    # FILTRO POR GÉNERO
    genero_seleccionado = request.GET.get('genero')

    if genero_seleccionado:
        libros = libros.filter(
            libros_generos__genero__id_genero=genero_seleccionado
        )

    # FILTRO POR DISPONIBILIDAD
    disponibilidad = request.GET.get('disponibilidad')

    if disponibilidad == 'disponible':
        libros = libros.filter(
            inventario__cantidad_disponible__gt=0
        )

    elif disponibilidad == 'agotado':
        libros = libros.filter(
            inventario__cantidad_disponible=0
        )

    contexto = {
        'libros': libros.distinct(),
        'generos': generos,
        'genero_seleccionado': genero_seleccionado,
        'disponibilidad_seleccionada': disponibilidad
    }

    return render(request, 'catalogo/catalogo.html', contexto)


def detalle_libro(request, id_libro):

    libro = get_object_or_404(
        Libro.objects.select_related('inventario').prefetch_related(
            'libros_generos__genero'
        ),
        id_libro=id_libro
    )

    contexto = {
        'libro': libro
    }

    return render(request, 'catalogo/detalle_libro.html', contexto)