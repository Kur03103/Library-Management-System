from django.urls import path
from . import views

urlpatterns = [
    path('my-fines/', views.MemberFineListView.as_view(), name='member_fines'),
]
