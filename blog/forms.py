# blog/forms.py
from django import forms
from .models import Articulo, Comentario

# ----------------------------------------------------------------------
# 1. Formulario para la Edición de Artículos (Usado principalmente por el Admin o el Autor)
# ----------------------------------------------------------------------

class ArticuloForm(forms.ModelForm):
    """
    Formulario utilizado para crear o editar instancias del modelo Articulo.
    Es necesario incluir 'slug' aquí para que Django Admin pueda acceder a él,
    incluso si se hace de solo lectura.
    """
    class Meta:
        model = Articulo
        # Incluye todos los campos que el usuario (o el admin) necesita ver/modificar.
        # Es fundamental que 'slug' esté en esta lista para evitar el KeyError.
        fields = ['titulo', 'contenido', 'imagen', 'estado', 'autor', 'categoria', 'slug']
        
        # Opcionalmente, personalizar los widgets.
        widgets = {
            'contenido': forms.Textarea(attrs={'rows': 10}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Hacemos que el campo 'slug' sea de solo lectura para las vistas front-end 
        # y para el administrador, ya que debe ser autogenerado a partir del título.
        if 'slug' in self.fields:
            self.fields['slug'].widget.attrs['readonly'] = True
            # También podrías ocultarlo visualmente si no quieres que aparezca
            # self.fields['slug'].widget = forms.HiddenInput()


# ----------------------------------------------------------------------
# 2. Formulario para la Creación de Comentarios
# ----------------------------------------------------------------------

class ComentarioForm(forms.ModelForm):
    """
    Formulario sencillo para que los usuarios puedan dejar comentarios en un artículo.
    """
    class Meta:
        model = Comentario
        # Pedimos el nombre anónimo (si no está logueado) y el cuerpo del comentario.
        # El 'articulo' y el 'autor_usuario' se llenan automáticamente en la vista.
        fields = ['nombre_anonimo', 'cuerpo']
        
        labels = {
            'nombre_anonimo': 'Tu Nombre (opcional)',
            'cuerpo': 'Comentario',
        }
        
        widgets = {
            'cuerpo': forms.Textarea(attrs={'rows': 4}),
        }

# ----------------------------------------------------------------------
# 3. Formulario para la Página de Contacto 
# ----------------------------------------------------------------------

class ContactoForm(forms.Form):
    """
    Formulario básico para que los visitantes envíen un mensaje por correo electrónico.
    """
    nombre = forms.CharField(
        max_length=100, 
        widget=forms.TextInput(attrs={'placeholder': 'Tu Nombre Completo'})
    )
    
    correo_electronico = forms.EmailField(
        label="Tu Correo Electrónico",
        widget=forms.EmailInput(attrs={'placeholder': 'ejemplo@correo.com'})
    )
    
    asunto = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Asunto del Mensaje'})
    )
    
    mensaje = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 6, 'placeholder': 'Escribe tu mensaje aquí...'})
    )