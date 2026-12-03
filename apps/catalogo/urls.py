from django.urls import path
from . import views
app_name = 'catalogo'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path('libro/<int:id_libro>/', views.detalle_libro, name='detalle_libro'),
]