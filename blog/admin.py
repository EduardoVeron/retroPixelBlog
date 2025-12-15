# blog/admin.py

from django.contrib import admin
from .models import Articulo, Categoria, Comentario, Perfil
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

# --- 1. CONFIGURACIÓN DEL MODELO ARTICULO ---

@admin.register(Articulo)
class ArticuloAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'autor', 'estado', 'fecha_creacion', 'slug')
    list_filter = ('estado', 'fecha_creacion', 'autor', 'categoria')
    search_fields = ('titulo', 'contenido')
    date_hierarchy = 'fecha_creacion'
    ordering = ('estado', '-fecha_creacion')

    # Le indicamos a Django Admin que el campo 'slug' debe ser autocompletado
    # (pre-populated) basándose en el campo 'titulo'.
    
    prepopulated_fields = {'slug': ('titulo',)} 

# --- 2. CONFIGURACIÓN DEL MODELO CATEGORIA ---

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug')
    # También autocompletamos el slug de la Categoría
    prepopulated_fields = {'slug': ('nombre',)}

# --- 3. CONFIGURACIÓN DEL MODELO COMENTARIO ---

@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('nombre_autor_o_anonimo', 'articulo', 'fecha_creacion', 'aprobado')
    list_filter = ('aprobado', 'fecha_creacion')
    search_fields = ('cuerpo', 'nombre_anonimo', 'articulo__titulo')
    actions = ['aprobar_comentarios'] # Acción personalizada

    # Mostrar correctamente el nombre del autor
    def nombre_autor_o_anonimo(self, obj):
        return obj.nombre_autor()
    nombre_autor_o_anonimo.short_description = 'Autor'

    # Acción para aprobar comentarios (Moderación)
    @admin.action(description='Marcar comentarios seleccionados como Aprobados')
    def aprobar_comentarios(self, request, queryset):
        # Aprobamos los seleccionados y guardamos
        count = queryset.update(aprobado=True)
        self.message_user(request, f'{count} comentarios marcados como aprobados.')
        
# --- 4. INTEGRACIÓN DEL PERFIL CON EL USUARIO

class PerfilInline(admin.StackedInline):
    # Permite editar el Perfil directamente en el formulario de edición de Usuario
    model = Perfil
    can_delete = False 
    verbose_name_plural = 'Perfil'
    
class CustomUserAdmin(BaseUserAdmin):
    # Agrega el Perfil Inline al modelo de Usuario
    inlines = (PerfilInline, )

# Desregistrar el Usuario base y registrar la versión personalizada
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)