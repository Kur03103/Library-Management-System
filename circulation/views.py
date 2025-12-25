from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, FormView, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.utils import timezone
from .models import BorrowTransaction
from .forms import IssueBookForm, ReturnBookForm
from catalog.models import BookCopy
from fines.models import Fine

class LibrarianRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser or self.request.user.groups.filter(name='Librarian').exists()

class IssueBookView(LoginRequiredMixin, LibrarianRequiredMixin, FormView):
    template_name = 'circulation/issue_book.html'
    form_class = IssueBookForm
    success_url = '/circulation/issue/'

    def form_valid(self, form):
        member = form.cleaned_data['member']
        copy = form.cleaned_data['copy']
        
        # Create transaction
        BorrowTransaction.objects.create(
            member=member,
            copy=copy,
            issued_by=self.request.user
        )
        
        # Update copy status
        copy.status = 'BORROWED'
        copy.save()
        
        messages.success(self.request, f"Book '{copy.book.title}' issued to {member.username}.")
        return super().form_valid(form)

class ReturnBookView(LoginRequiredMixin, LibrarianRequiredMixin, FormView):
    template_name = 'circulation/return_book.html'
    form_class = ReturnBookForm
    success_url = '/circulation/return/'

    def form_valid(self, form):
        transaction = form.cleaned_data['copy_code'] # This is the tx object from clean method
        
        transaction.return_date = timezone.now()
        transaction.status = 'RETURNED'
        transaction.save()
        
        # Update Copy
        copy = transaction.copy
        copy.status = 'AVAILABLE'
        copy.save()
        
        # Calculate Fine
        fine_amount = transaction.calculate_fine()
        if fine_amount > 0:
            Fine.objects.create(
                transaction=transaction,
                amount=fine_amount
            )
            messages.warning(self.request, f"Book Returned. LATE FEE: ${fine_amount}")
        else:
            messages.success(self.request, "Book Returned Successfully. No fines.")
            
        return super().form_valid(form)

class MemberBorrowHistoryView(LoginRequiredMixin, ListView):
    model = BorrowTransaction
    template_name = 'circulation/member_history.html'
    context_object_name = 'transactions'

    def get_queryset(self):
        return BorrowTransaction.objects.filter(member=self.request.user).order_by('-issue_date')

class TransactionListView(LoginRequiredMixin, LibrarianRequiredMixin, ListView):
    model = BorrowTransaction
    template_name = 'circulation/transaction_list.html'
    context_object_name = 'transactions'
    paginate_by = 20
    ordering = ['-issue_date']
