from decimal import Decimal
from apps.inventario.models import Inventario
from apps.catalogo.models import Libro

from apps.inventario.models import Inventario


class Carrito:

    def __init__(self, request):

        self.session = request.session

        carrito = self.session.get('carrito')

        if not carrito:
            carrito = self.session['carrito'] = {}

        self.carrito = carrito


    def agregar(self, libro, cantidad=1):

        id_libro = str(libro.id_libro)

        inventario = Inventario.objects.filter(
            libro=libro
        ).first()

        if inventario is None:
            return False

        cantidad_actual = self.carrito.get(
            id_libro, {}
        ).get('cantidad', 0)

        nueva_cantidad = cantidad_actual + cantidad

        if nueva_cantidad > inventario.cantidad_disponible:
            return False

        if id_libro not in self.carrito:
            self.carrito[id_libro] = {
                'cantidad': 0,
                'precio': str(libro.precio)
            }

        self.carrito[id_libro]['cantidad'] = nueva_cantidad

        self.guardar()

        return True


    def actualizar_cantidad(self, libro, cantidad):
        id_libro = str(libro.id_libro)

        if id_libro not in self.carrito:
            return False

        if cantidad < 1:
            return False

        try:
            inventario = Inventario.objects.get(libro=libro)
        except Inventario.DoesNotExist:
            return False

        if cantidad > inventario.cantidad_disponible:
            return False

        self.carrito[id_libro]['cantidad'] = cantidad
        self.guardar()

        return True

    
    def guardar(self):

        self.session['carrito'] = self.carrito
        self.session.modified = True


    def eliminar(self, libro):

        id_libro = str(libro.id_libro)

        if id_libro in self.carrito:
            del self.carrito[id_libro]
            self.guardar()


    def limpiar(self):

        self.session['carrito'] = {}
        self.session.modified = True


    def obtener_libros(self):

        ids = self.carrito.keys()

        libros = Libro.objects.filter(id_libro__in=ids)

        resultado = []

        for libro in libros:

            id_libro = str(libro.id_libro)

            if id_libro in self.carrito:

                item = self.carrito[id_libro]

                resultado.append({
                    'libro': libro,
                    'cantidad': item['cantidad'],
                    'precio': Decimal(item['precio']),
                    'subtotal': Decimal(item['precio']) * item['cantidad']
                })

        return resultado


    def obtener_total(self):

        total = Decimal('0.00')

        for item in self.obtener_libros():
            total += item['subtotal']

        return total