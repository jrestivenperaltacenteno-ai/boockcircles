from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('libro/<int:libro_id>/', views.detalle_libro, name='detalle_libro'),
    path('libro/<int:libro_id>/leer/', views.leer_libro, name='leer_libro'),
    path('libro/<int:libro_id>/ai/', views.ai_chat, name='ai_chat'),
    path('ai/chat/', views.ai_chat, name='ai_chat_global'),
    path('perfil/', views.perfil_usuario, name='perfil_usuario'),
    path('perfil/editar/', views.editar_perfil, name='editar_perfil'),
    path('libro/<int:libro_id>/borrar/', views.borrar_libro, name='borrar_libro'),
    path('libro/nuevo/', views.registro_libro, name='registro_libro'),
    path('login/', views.login_usuario, name='login_usuario'),
    path('logout/', views.logout_usuario, name='logout_usuario'),
    path('registro/', views.registro_usuario, name='registro_usuario'),
]


