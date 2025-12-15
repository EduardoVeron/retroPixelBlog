# blog/models.py

from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse

# ----------------------------------------------------------------------
# 1. Modelo Categoría
# ----------------------------------------------------------------------

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        # Genera automáticamente el slug si está vacío
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('categoria', kwargs={'categoria_slug': self.slug})


# ----------------------------------------------------------------------
# 2. Modelo Artículo
# ----------------------------------------------------------------------

class Articulo(models.Model):
    ESTADO_OPCIONES = (
        ('BORRADOR', 'Borrador'),
        ('PUBLICADO', 'Publicado'),
    )

    titulo = models.CharField(max_length=200,unique=True)
    slug = models.SlugField(max_length=200,unique=True, blank=True) # Editable=False es clave aquí
    contenido = models.TextField()
    imagen = models.ImageField(upload_to='articulos/', blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    estado = models.CharField(max_length=10, choices=ESTADO_OPCIONES, default='BORRADOR')

    # Relaciones
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articulos_blog')
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, related_name='articulos')

    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name = 'Artículo'
        verbose_name_plural = 'Artículos'

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        # Genera el slug automáticamente antes de guardar, basado en el título
        if not self.slug or self.pk is None: 
            self.slug = slugify(self.titulo)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('detalle_articulo', kwargs={'articulo_slug': self.slug})


# ----------------------------------------------------------------------
# 3. Modelo Comentario
# ----------------------------------------------------------------------

class Comentario(models.Model):
    articulo = models.ForeignKey(Articulo, on_delete=models.CASCADE, related_name='comentarios')
    
    # Si el usuario está logueado, se guarda aquí. Si no lo está, se puede dejar vacío.
    autor_usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Nombre para usuarios no logueados (anónimos)
    nombre_anonimo = models.CharField(max_length=80, blank=True) 
    
    cuerpo = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    aprobado = models.BooleanField(default=False) # Para moderación

    class Meta:
        ordering = ['fecha_creacion']
        verbose_name = 'Comentario'
        verbose_name_plural = 'Comentarios'

    def __str__(self):
        return f'Comentario de {self.nombre_autor()} en {self.articulo.titulo}'

    def nombre_autor(self):
        # Retorna el nombre de usuario si está logueado, de lo contrario, el nombre anónimo
        if self.autor_usuario:
            return self.autor_usuario.username
        return self.nombre_anonimo if self.nombre_anonimo else "Anónimo"

# ----------------------------------------------------------------------
# 4. Modelo Perfil (Extiende el modelo User de Django)
# ----------------------------------------------------------------------

class Perfil(models.Model):
    TIPO_PERFIL_OPCIONES = (
        ('miembro', 'Miembro'),
        ('colaborador', 'Colaborador'), 
    )
    
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True, verbose_name='Biografía')
    avatar = models.ImageField(upload_to='perfiles/', blank=True, null=True)
    
    tipo_perfil = models.CharField(max_length=15, choices=TIPO_PERFIL_OPCIONES, default='miembro')
    
    # Campos adicionales del perfil
    web = models.URLField(blank=True, verbose_name='Sitio Web')
    twitter = models.URLField(blank=True)
    

    class Meta:
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfiles'

    def __str__(self):
        return f'Perfil de {self.user.username}'