from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from .models import Libro, Resena
from .forms import ResenaForm, LibroForm
from django.db.models import Avg
from django.template.loader import render_to_string
from django.views.decorators.csrf import csrf_exempt
import io
import json

from xhtml2pdf import pisa

def home(request):
    sort = request.GET.get('sort', 'fecha')
    libros = Libro.objects.all()
    
    if sort == 'puntuacion':
        libros = libros.annotate(avg_rating=Avg('resenas__puntuacion')).order_by('-avg_rating')
    elif sort == 'antiguos':
        libros = libros.order_by('fecha_agregado')
    else:
        libros = libros.order_by('-fecha_agregado')
    
    return render(request, 'libros/home.html', {'libros': libros, 'current_sort': sort})

def detalle_libro(request, libro_id):
    libro = get_object_or_404(Libro, pk=libro_id)
    resenas = libro.resenas.all().order_by('-fecha_publicacion')
    
    if request.method == 'POST':
        if request.user.is_authenticated:
            form = ResenaForm(request.POST)
            if form.is_valid():
                resena = form.save(commit=False)
                resena.libro = libro
                resena.usuario = request.user
                resena.save()
                return redirect('detalle_libro', libro_id=libro.id)
        else:
            return redirect('login_usuario')
    else:
        form = ResenaForm()
        
    return render(request, 'libros/detalle.html', {
        'libro': libro,
        'resenas': resenas,
        'form': form
    })

def leer_libro(request, libro_id):
    libro = get_object_or_404(Libro, pk=libro_id)
    if libro.url_original:
        return redirect(libro.url_original)
    return render(request, 'libros/leer.html', {'libro': libro})

@csrf_exempt
def ai_chat(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            libro_id = data.get('libro_id')
            message = data.get('message', '').lower()
            
            # If no libro_id is provided, provide a general response
            if not libro_id:
                if 'hola' in message or 'quien eres' in message:
                    return JsonResponse({'response': '¡Hola! Soy el asistente de BookCircle. Si entras al detalle de un libro, podré darte resúmenes y análisis específicos de esa obra.'})
                return JsonResponse({'response': 'Para ayudarte mejor, por favor navega hasta la página de un libro específico y hazme tu pregunta allí.'})

            libro = get_object_or_404(Libro, pk=libro_id)
            
            ai_knowledge = {
                'El Principito': {
                    'resumen': 'Una obra maestra sobre la inocencia y la naturaleza humana. El Principito nos enseña que "lo esencial es invisible a los ojos".',
                    'temas': 'amistad, soledad, amor y la crítica a la mentalidad adulta.',
                    'autor': 'Antoine de Saint-Exupéry'
                },
                '1984': {
                    'resumen': 'Una distopía sobre el control absoluto del Estado y la vigilancia totalitaria.',
                    'temas': 'totalitarismo, control social, manipulación del lenguaje.',
                    'autor': 'George Orwell'
                },
                'Cien años de Soledad': {
                    'resumen': ' la saga épica de la familia Buendía en Macondo, donde lo fantástico y lo real se entrelazan.',
                    'temas': 'realismo mágico, destino, familia y soledad.',
                    'autor': 'Gabriel García Márquez'
                },
            }
            
            book_info = ai_knowledge.get(libro.titulo, {
                'resumen': f'Es una obra fascinante basada en su sinopsis: {libro.sinopsis}',
                'temas': 'temas profundos de la condición humana',
                'autor': libro.autor
            })

            if 'resumen' in message or 'que trata' in message or 'hace' in message:
                response = f"El libro '{libro.titulo}' trata sobre: {book_info['resumen']}"
            elif 'autor' in message or 'quien escribió' in message:
                response = f"El autor de esta obra es {book_info['autor']}."
            elif 'temas' in message or 'analisis' in message:
                response = f"Los temas principales de este libro son: {book_info['temas']}."
            else:
                response = f"Interesante pregunta sobre '{libro.titulo}'. Te sugiero analizar su sinopsis: {libro.sinopsis}. ¿Te gustaría un resumen o saber los temas principales?"
                
            return JsonResponse({'response': response})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return HttpResponse("Método no permitido", status=405)


def perfil_usuario(request):
    if not request.user.is_authenticated:
        return redirect('login_usuario')
    
    resenas = Resena.objects.filter(usuario=request.user).select_related('libro')
    libros_propios = Libro.objects.filter(usuario=request.user)
    return render(request, 'libros/perfil.html', {
        'resenas': resenas,
        'libros_propios': libros_propios,
        'usuario': request.user
    })

def borrar_libro(request, libro_id):
    if not request.user.is_authenticated:
        return redirect('login_usuario')
    
    libro = get_object_or_404(Libro, pk=libro_id)
    if libro.usuario == request.user:
        libro.delete()
    return redirect('perfil_usuario')

def editar_perfil(request):
    if not request.user.is_authenticated:
        return redirect('login_usuario')
    
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        return redirect('perfil_usuario')
    
    return render(request, 'libros/editar_perfil.html', {'usuario': request.user})

def login_usuario(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'libros/login.html', {'form': form})

def logout_usuario(request):
    logout(request)
    return redirect('home')

def registro_usuario(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'libros/registro.html', {'form': form})

def registro_libro(request):
    if not request.user.is_authenticated:
        return redirect('login_usuario')
    
    if request.method == 'POST':
        form = LibroForm(request.POST, request.FILES)
        if form.is_valid():
            libro = form.save(commit=False)
            libro.usuario = request.user
            libro.save()
            return redirect('home')
    else:
        form = LibroForm()
    return render(request, 'libros/registro_libro.html', {'form': form})







def perfil_usuario(request):
    if not request.user.is_authenticated:
        return redirect('login_usuario')
    
    resenas = Resena.objects.filter(usuario=request.user).select_related('libro')
    return render(request, 'libros/perfil.html', {
        'resenas': resenas,
        'usuario': request.user
    })

def login_usuario(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'libros/login.html', {'form': form})

def logout_usuario(request):
    logout(request)
    return redirect('home')

def registro_usuario(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'libros/registro.html', {'form': form})

def registro_libro(request):
    if not request.user.is_authenticated:
        return redirect('login_usuario')
    
    if request.method == 'POST':
        form = LibroForm(request.POST, request.FILES)
        if form.is_valid():
            libro = form.save()
            libro.usuario = request.user
            libro.save()
            return redirect('home')
    else:
        form = LibroForm()
    return render(request, 'libros/registro_libro.html', {'form': form})

