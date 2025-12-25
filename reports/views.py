from django.shortcuts import render
from django.views.generic import TemplateView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Sum
from django.utils import timezone
from django.http import HttpResponse
import csv
from catalog.models import Book, BookCopy
from circulation.models import BorrowTransaction
from fines.models import Fine
from django.contrib.auth.models import User

class LibrarianRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser or self.request.user.groups.filter(name='Librarian').exists()

class LibrarianDashboardView(LoginRequiredMixin, LibrarianRequiredMixin, TemplateView):
    template_name = 'reports/librarian_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        
        context['total_books'] = Book.objects.count()
        context['total_copies'] = BookCopy.objects.count()
        context['available_copies'] = BookCopy.objects.filter(status='AVAILABLE').count()
        context['active_members'] = User.objects.filter(groups__name='Member').count()
        
        context['issued_today'] = BorrowTransaction.objects.filter(issue_date__date=today).count()
        context['returned_today'] = BorrowTransaction.objects.filter(return_date__date=today).count()
        
        # Determine actual overdue count (status or date check)
        # Using status OVERDUE or ISSUED + Date > Now
        context['overdue_count'] = BorrowTransaction.objects.filter(
            status='ISSUED', due_date__lt=timezone.now()
        ).count() + BorrowTransaction.objects.filter(status='OVERDUE').count()
        
        context['total_fines_unpaid'] = Fine.objects.filter(paid_status=False).aggregate(Sum('amount'))['amount__sum'] or 0
        
        return context

class MemberDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'reports/member_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        borrows = BorrowTransaction.objects.filter(member=user, status__in=['ISSUED', 'OVERDUE'])
        context['currently_borrowed'] = borrows.count()
        
        # Due soon (next 7 days)
        limit = timezone.now() + timezone.timedelta(days=7)
        context['due_soon'] = borrows.filter(due_date__lte=limit, due_date__gte=timezone.now())
        
        context['overdue_list'] = borrows.filter(due_date__lt=timezone.now())
        
        # Fines
        context['unpaid_fines'] = Fine.objects.filter(transaction__member=user, paid_status=False).aggregate(Sum('amount'))['amount__sum'] or 0
        
        return context

# Report Views with Export
def export_books_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="books_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Title', 'ISBN', 'Category', 'Authors', 'Copies'])
    
    for book in Book.objects.all():
        authors = ", ".join([a.name for a in book.authors.all()])
        writer.writerow([book.title, book.isbn, book.category, authors, book.bookcopy_set.count()])
        
    return response

def export_issued_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="issued_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Transaction ID', 'Member', 'Book', 'Issued Date', 'Due Date', 'Status'])
    
    for tx in BorrowTransaction.objects.all():
        writer.writerow([tx.id, tx.member.username, tx.copy.book.title, tx.issue_date, tx.due_date, tx.status])
        
    return response

class ReportsHomeView(LoginRequiredMixin, LibrarianRequiredMixin, TemplateView):
    template_name = 'reports/reports_home.html'
