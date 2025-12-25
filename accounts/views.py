from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.views.generic import CreateView, DetailView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .forms import UserRegistrationForm
from .models import Profile
import uuid

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Add extra profile data
            user.profile.phone = form.cleaned_data['phone']
            user.profile.address = form.cleaned_data['address']
            # Generate membership ID
            user.profile.membership_id = str(uuid.uuid4())[:8].upper()
            user.profile.save()
            
            # Assign Member group by default
            group, created = Group.objects.get_or_create(name='Member')
            user.groups.add(group)
            
            messages.success(request, 'Registration successful. You can now login.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile.html'
