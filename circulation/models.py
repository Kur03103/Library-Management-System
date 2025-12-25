from django.db import models
from django.contrib.auth.models import User
from catalog.models import BookCopy, Book
from datetime import timedelta
from django.utils import timezone

def get_due_date():
    return timezone.now() + timedelta(days=14)

class BorrowTransaction(models.Model):
    STATUS_CHOICES = (
        ('ISSUED', 'Issued'),
        ('RETURNED', 'Returned'),
        ('OVERDUE', 'Overdue'), # Can be calculated, but good to have explicit status too
        ('LOST', 'Lost'),
    )

    member = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrows')
    copy = models.ForeignKey(BookCopy, on_delete=models.CASCADE)
    issued_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='issued_transactions')
    
    issue_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(default=get_due_date)
    return_date = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ISSUED')
    
    def __str__(self):
        return f"{self.member.username} - {self.copy.book.title} ({self.status})"

    def calculate_fine(self):
        if not self.return_date:
            return 0
        
        # Naive implementation: if returned after due date
        if self.return_date > self.due_date:
            delta = self.return_date - self.due_date
            return delta.days * 5 # 5 units per day
        return 0
    
    @property
    def is_overdue(self):
        if self.status == 'RETURNED':
            return False
        return timezone.now() > self.due_date
