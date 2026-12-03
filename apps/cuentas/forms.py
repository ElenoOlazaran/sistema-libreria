from django import forms
from django.core.validators import RegexValidator
from .models import Cliente


# Validador para teléfonos mexicanos de 10 dígitos
telefono_validator = RegexValidator(
    regex=r'^\d{10}$',
    message='El teléfono debe contener exactamente 10 dígitos.'
)


class ClienteInvitadoForm(forms.ModelForm):

    telefono = forms.CharField(
        required=True,
        validators=[telefono_validator],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej. 8341234567',
            'maxlength': '10',
            'inputmode': 'numeric',
            'pattern': '[0-9]{10}',
            'oninput': "this.value = this.value.replace(/[^0-9]/g, '').slice(0, 10)"
        })
    )

    class Meta:
        model = Cliente
        fields = [
            'nombre',
            'apellido',
            'correo',
            'telefono'
        ]

        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tu nombre'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tus apellidos'
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'correo@ejemplo.com'
            }),
        }


class RegistroClienteForm(forms.Form):

    nombre = forms.CharField(
        max_length=100,
        label='Nombre',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tu nombre'
        })
    )

    apellido = forms.CharField(
        max_length=100,
        label='Apellidos',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tus apellidos'
        })
    )

    correo = forms.EmailField(
        max_length=150,
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'correo@ejemplo.com'
        })
    )

    telefono = forms.CharField(
        max_length=10,
        label='Teléfono',
        validators=[telefono_validator],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej. 8341234567',
            'maxlength': '10',
            'inputmode': 'numeric',
            'pattern': '[0-9]{10}',
            'oninput': "this.value = this.value.replace(/[^0-9]/g, '').slice(0, 10)"
        })
    )

    contrasena = forms.CharField(
        min_length=8,
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mínimo 8 caracteres'
        })
    )

    confirmar_contrasena = forms.CharField(
        label='Confirmar contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Repite tu contraseña'
        })
    )

    def clean(self):
        cleaned_data = super().clean()

        contrasena = cleaned_data.get('contrasena')
        confirmar = cleaned_data.get('confirmar_contrasena')

        if contrasena and confirmar and contrasena != confirmar:
            self.add_error(
                'confirmar_contrasena',
                'Las contraseñas no coinciden.'
            )

        return cleaned_data



class InicioSesionForm(forms.Form):

    correo = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'correo@ejemplo.com'
        })
    )

    contrasena = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tu contraseña'
        })
    )
