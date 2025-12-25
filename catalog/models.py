from django.db import models
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

class Author(models.Model):
    name = models.CharField(max_length=200)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Publisher(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField(blank=True)
    contact = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField('ISBN', max_length=13, unique=True, help_text='13 Character ISBN number')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    publisher = models.ForeignKey(Publisher, on_delete=models.SET_NULL, null=True)
    authors = models.ManyToManyField(Author)
    edition = models.CharField(max_length=50, blank=True)
    language = models.CharField(max_length=50, default='English')
    publish_year = models.PositiveIntegerField(blank=True, null=True)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to='covers/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('book_detail', args=[str(self.id)])
    
    @property
    def available_copies(self):
        return self.bookcopy_set.filter(status='AVAILABLE').count()

class BookCopy(models.Model):
    STATUS_CHOICES = (
        ('AVAILABLE', 'Available'),
        ('BORROWED', 'Borrowed'),
        ('LOST', 'Lost'),
        ('MAINTENANCE', 'Maintenance'),
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')
    copy_code = models.CharField(max_length=20, unique=True, help_text="Unique ID for this physical copy")

    class Meta:
        verbose_name_plural = "Book Copies"

    def __str__(self):
        return f"{self.book.title} [{self.copy_code}]"
