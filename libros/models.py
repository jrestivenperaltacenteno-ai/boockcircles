from django.db import models
from django.contrib.auth.models import User

class Libro(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=100)
    sinopsis = models.TextField()
    contenido = models.TextField(blank=True, null=True)
    archivo_pdf = models.FileField(upload_to='libros_pdf/', blank=True, null=True)
    url_original = models.URLField(blank=True, null=True)
    anio_publicacion = models.IntegerField(blank=True, null=True)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='libros_agregados', null=True, blank=True)
    fecha_agregado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo


class Resena(models.Model):
    libro = models.ForeignKey(Libro, on_delete=models.CASCADE, related_name='resenas')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    comentario = models.TextField()
    puntuacion = models.IntegerField()
    fecha_publicacion = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return f"Reseña de {self.libro.titulo} por {self.usuario.username}"
