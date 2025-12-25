from django.views.generic import ListView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Fine

class MemberFineListView(LoginRequiredMixin, ListView):
    model = Fine
    template_name = 'fines/member_fines.html'
    context_object_name = 'fines'

    def get_queryset(self):
        return Fine.objects.filter(transaction__member=self.request.user)
