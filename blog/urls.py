# blog/urls.py
from django.urls import path
from . import views

# Necesario para el uso de 'blog:nombre_url' en las plantillas
app_name = 'blog' 

urlpatterns = [
    # 1. Rutas Públicas (Índice)
    path('', views.lista_articulos, name='lista_articulos'),
    
    # 2. Rutas de Autenticación
    path('registro/', views.registro_usuario, name='registro_usuario'),
    
    # 3. Rutas CRUD (Orden crítico: lo estático va antes que lo dinámico)
    
    # URL para la vista estática "Acerca de"
    path('acerca-de/', views.acerca_de, name='acerca_de'),
    
    # URL para la vista de Contacto
    path('contacto/', views.contacto, name='contacto'),
        
    # A. Crear - Debe ir aquí para que no colisione con el slug
    path('articulo/crear/', views.ArticuloCrear.as_view(), name='articulo_crear'), 
    
    # B. Detalle, Editar y Eliminar (Usan el slug dinámico)
    path('articulo/<slug:slug>/', views.detalle_articulo, name='detalle_articulo'),
    path('articulo/<slug:slug>/editar/', views.ArticuloEditar.as_view(), name='articulo_editar'),
    path('articulo/<slug:slug>/eliminar/', views.ArticuloEliminar.as_view(), name='articulo_eliminar'),
]