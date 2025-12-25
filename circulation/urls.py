from django.urls import path
from . import views

urlpatterns = [
    path('issue/', views.IssueBookView.as_view(), name='issue_book'),
    path('return/', views.ReturnBookView.as_view(), name='return_book'),
    path('history/', views.MemberBorrowHistoryView.as_view(), name='member_history'),
    path('transactions/', views.TransactionListView.as_view(), name='all_transactions'),
]
