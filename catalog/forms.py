from django import forms
from .models import Book, BookCopy

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = '__all__'

class BookCopyForm(forms.ModelForm):
    class Meta:
        model = BookCopy
        fields = '__all__'
