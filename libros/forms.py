from django import forms
from .models import Resena, Libro

class ResenaForm(forms.ModelForm):
    class Meta:
        model = Resena
        fields = ['comentario', 'puntuacion']
        widgets = {
            'comentario': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Escribe tu opinión...'}),
            'puntuacion': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '5', 'placeholder': '1-5'}),
        }

    def clean_puntuacion(self):
        puntuacion = self.cleaned_data.get('puntuacion')
        if puntuacion < 1 or puntuacion > 5:
            raise forms.ValidationError("La puntuación debe estar entre 1 y 5 estrellas.")
        return puntuacion

class LibroForm(forms.ModelForm):
    class Meta:
        model = Libro
        fields = ['titulo', 'autor', 'anio_publicacion', 'sinopsis', 'contenido', 'archivo_pdf', 'url_original']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. El Quijote'}),
            'autor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del autor'}),
            'anio_publicacion': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ej. 1605'}),
            'sinopsis': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Cuenta de qué trata el libro...'}),
            'contenido': forms.Textarea(attrs={'class': 'form-control', 'rows': 10, 'placeholder': 'Escribe aquí el contenido completo del libro...'}),
            'archivo_pdf': forms.FileInput(attrs={'class': 'form-control'}),
            'url_original': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://ejemplo.com/libro-original.pdf'}),
        }
