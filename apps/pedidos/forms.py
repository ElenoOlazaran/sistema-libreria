
from django import forms


class ConsultarPedidoForm(forms.Form):

    numero_pedido = forms.CharField(
        max_length=30,
        label='Número de pedido',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej. PED-XXXXXXXX'
        })
    )

    correo = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'correo@ejemplo.com'
        })
    )
