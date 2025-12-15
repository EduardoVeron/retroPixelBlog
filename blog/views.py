# blog/views.py

# Importaciones necesarias
from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404 

from django.core.mail import send_mail 
from django.contrib import messages    
from django.urls import reverse        # <--- NUEVO (Necesario para el redirect)


from .models import Articulo, Categoria, Comentario, Perfil
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm 
from django.db.models import Q 
from django.core.paginator import Paginator 
from django.views.generic import CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from .forms import ArticuloForm, ComentarioForm, ContactoForm 

# --- VISTAS PÚBLICAS ---

def lista_articulos(request):
    # Solo mostrar artículos publicados
    # Aquí es donde se excluyen los borradores para los visitantes
    articulos = Articulo.objects.filter(estado__iexact='publicado')
    categorias = Categoria.objects.all()

    # Filtros y búsqueda
    busqueda = request.GET.get('q')
    filtro_cat = request.GET.get('categoria')
    filtro_orden = request.GET.get('orden', '-fecha_creacion')

    if busqueda:
        articulos = articulos.filter(
            Q(titulo__icontains=busqueda) | 
            Q(contenido__icontains=busqueda) |
            Q(autor__username__icontains=busqueda)
        )
    
    if filtro_cat:
        articulos = articulos.filter(categoria__slug=filtro_cat)

    if filtro_orden in ['-fecha_creacion', 'titulo', '-titulo', 'fecha_creacion']:
        articulos = articulos.order_by(filtro_orden)
    
    # Paginación
    paginator = Paginator(articulos, 5) # Mostrar 5 artículos por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    contexto = {
        'page_obj': page_obj,
        'categorias': categorias,
        'filtro_orden': filtro_orden, 
        'busqueda': busqueda
    }
    return render(request, 'blog/lista_articulos.html', contexto)


def detalle_articulo(request, slug):
    # 1. Intentamos obtener el artículo
    articulo = get_object_or_404(Articulo, slug=slug)
    
    # 2. Lógica de Permisos: Si es un 'borrador', chequeamos si el usuario tiene derecho a verlo
    if articulo.estado == 'borrador':
        # Permisos: Debe ser el autor O un superusuario
        if not (request.user.is_authenticated and (articulo.autor == request.user or request.user.is_superuser)):
             # Si no es el autor ni el administrador, lanzamos 404
             raise Http404("El artículo no existe o no está publicado.")
             
    # Si el artículo es visible (publicado o borrador con permiso), continuamos.

    comentarios = articulo.comentarios.filter(aprobado=True) 

    # --- Lógica de Comentarios ---
    if request.method == 'POST':
        form = ComentarioForm(request.POST)
        if form.is_valid():
            nuevo_comentario = form.save(commit=False)
            nuevo_comentario.articulo = articulo
            
            if request.user.is_authenticated:
                nuevo_comentario.autor = request.user
                nuevo_comentario.nombre_anonimo = None 
                nuevo_comentario.email_anonimo = None
            
            # Moderación: Admin publica, otros necesitan aprobación
            if request.user.is_superuser:
                nuevo_comentario.aprobado = True 
            else:
                nuevo_comentario.aprobado = False 
                
            nuevo_comentario.save()
            return redirect('blog:detalle_articulo', slug=articulo.slug)
    else:
        if request.user.is_authenticated:
            # Inicializamos el formulario con datos del usuario autenticado si es posible
            form = ComentarioForm(initial={'nombre_anonimo': request.user.username, 
                                           'email_anonimo': request.user.email})
        else:
            form = ComentarioForm()
    # --- Fin Lógica de Comentarios ---

    contexto = {
        'articulo': articulo,
        'comentarios': comentarios,
        'form_comentario': form, 
    }
    return render(request, 'blog/detalle_articulo.html', contexto)


# --- VISTAS DE AUTENTICACIÓN ---

def registro_usuario(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Asignar el perfil de Miembro y crear la instancia de Perfil
            Perfil.objects.create(usuario=user, tipo_perfil='miembro')
            
            login(request, user)
            return redirect('blog:lista_articulos')
    else:
        form = UserCreationForm()
        
    return render(request, 'blog/registro.html', {'form': form})


# --- VISTAS DE ARTÍCULO (CRUD - Class Based Views) ---

# Clase Base para verificar si el usuario es el autor o Admin
class EsAutorOMiembro(UserPassesTestMixin):
    def test_func(self):
        # 1. Obtenemos el objeto (Articulo)
        articulo = self.get_object()
        
        # 2. Comparamos por ID (la manera más segura)
        # Permiso: Debe ser Superusuario O el ID del autor es igual al ID del usuario actual
        return self.request.user.is_superuser or articulo.autor.id == self.request.user.id

# 1. Crear Artículo
class ArticuloCrear(LoginRequiredMixin, CreateView):
    model = Articulo
    form_class = ArticuloForm
    template_name = 'blog/articulo_formulario.html'
    
    def get_success_url(self):
        # Redirigir al detalle del artículo recién creado
        return reverse_lazy('blog:detalle_articulo', kwargs={'slug': self.object.slug})

    def form_valid(self, form):
        form.instance.autor = self.request.user
        
        # Lógica de Moderación: 
        # Si el usuario es Miembro, el artículo se guarda como 'borrador'.
        if hasattr(self.request.user, 'perfil') and self.request.user.perfil.tipo_perfil == 'miembro':
            form.instance.estado = 'borrador'
        
        return super().form_valid(form)

# 2. Editar Artículo
class ArticuloEditar(LoginRequiredMixin, EsAutorOMiembro, UpdateView):
    model = Articulo
    form_class = ArticuloForm
    template_name = 'blog/articulo_formulario.html'
    
    def get_success_url(self):
        return reverse_lazy('blog:detalle_articulo', kwargs={'slug': self.object.slug})

# 3. Eliminar Artículo
class ArticuloEliminar(LoginRequiredMixin, EsAutorOMiembro, DeleteView):
    model = Articulo
    template_name = 'blog/articulo_confirm_delete.html'
    success_url = reverse_lazy('blog:lista_articulos')


# --- VISTAS ESTÁTICAS ---

def acerca_de(request):
    return render(request, 'blog/acerca_de.html')

def contacto(request):
    
    """
    Maneja la lógica del formulario de contacto (envío de correo).
    """
    if request.method == 'POST':
        formulario = ContactoForm(request.POST)
        
        if formulario.is_valid():
            # Obtener datos del formulario
            nombre = formulario.cleaned_data['nombre']
            email = formulario.cleaned_data['correo_electronico']
            asunto = formulario.cleaned_data['asunto']
            mensaje = formulario.cleaned_data['mensaje']

            # 1. Construir el mensaje completo para el receptor (yo)
            mensaje_completo = f"De: {nombre} <{email}>\nAsunto: {asunto}\n\nMensaje:\n{mensaje}"

            try:
                # 2. Enviar el correo electrónico
                send_mail(
                    subject=f"Contacto Web: {asunto}",
                    message=mensaje_completo,
                    from_email='webmaster@retropixelblog.com', # DEBE coincidir con EMAIL_HOST_USER en settings.py
                    recipient_list=['tu_correo_de_destino@ejemplo.com'], # <-- CAMBIAR ESTO POR MI CORREO REAL
                    fail_silently=False, 
                )
                messages.success(request, '¡Gracias! Tu mensaje ha sido enviado con éxito. Te responderemos pronto.')
                # Redirigir para prevenir reenvío del formulario (patrón PRG)
                return redirect(reverse('blog:contacto')) 

            except Exception as e:
                messages.error(request, f'Hubo un problema al intentar enviar el mensaje: {e}')
                
    else:
        # Si es un método GET (primera carga), inicializa un formulario vacío
        formulario = ContactoForm()

    contexto = {
        'formulario': formulario,
    }
    return render(request, 'blog/contacto.html', contexto)