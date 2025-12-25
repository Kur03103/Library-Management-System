from django.shortcuts import render, get_object_or_404, redirect # test comment
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy, reverse
from django.db.models import Q, Count
from .models import Book, BookCopy, Category, Author, Publisher
from .forms import BookForm, BookCopyForm

# Mixin to check if user is Librarian or Admin
class LibrarianRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser or self.request.user.groups.filter(name='Librarian').exists()

class BookListView(ListView):
    model = Book
    template_name = 'catalog/book_list.html'
    context_object_name = 'books'
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')
        category = self.request.GET.get('category')
        
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(isbn__icontains=query) |
                Q(authors__name__icontains=query)
            ).distinct()
            
        if category:
            queryset = queryset.filter(category__id=category)
            
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

class BookDetailView(DetailView):
    model = Book
    template_name = 'catalog/book_detail.html'

# Librarian Management Views
class BookCreateView(LoginRequiredMixin, LibrarianRequiredMixin, CreateView):
    model = Book
    fields = '__all__' # Or use form_class
    template_name = 'catalog/book_form.html'
    success_url = reverse_lazy('book_list')

class BookUpdateView(LoginRequiredMixin, LibrarianRequiredMixin, UpdateView):
    model = Book
    fields = '__all__'
    template_name = 'catalog/book_form.html'
    success_url = reverse_lazy('book_list')

class BookDeleteView(LoginRequiredMixin, LibrarianRequiredMixin, DeleteView):
    model = Book
    template_name = 'catalog/book_confirm_delete.html'
    success_url = reverse_lazy('book_list')

class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['latest_books'] = Book.objects.order_by('-created_at')[:4]
        context['total_books'] = Book.objects.count()
        context['categories'] = Category.objects.all()
        return context

def dashboard_redirect(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('librarian_dashboard')
        return redirect('member_dashboard')
    return redirect('login')
