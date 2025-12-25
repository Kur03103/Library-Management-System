from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/librarian/', views.LibrarianDashboardView.as_view(), name='librarian_dashboard'),
    path('dashboard/member/', views.MemberDashboardView.as_view(), name='member_dashboard'),
    path('all/', views.ReportsHomeView.as_view(), name='reports_home'),
    path('export/books/', views.export_books_csv, name='export_books_csv'),
    path('export/issued/', views.export_issued_csv, name='export_issued_csv'),
]
