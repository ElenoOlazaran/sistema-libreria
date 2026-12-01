from django.urls import path
from . import views


urlpatterns = [

    path('', views.ver_carrito, name='ver_carrito'),
    path('agregar/<int:id_libro>/', views.agregar_carrito, name='agregar_carrito'),
    path('eliminar/<int:id_libro>/', views.eliminar_carrito, name='eliminar_carrito'),
    path('actualizar/<int:id_libro>/', views.actualizar_carrito, name='actualizar_carrito'),
    path('finalizar/', views.finalizar_compra, name='finalizar_compra'),
    path('consultar/', views.consultar_pedido, name='consultar_pedido'),
    path('confirmacion/', views.confirmacion_pedido, name='confirmacion_pedido'),

]