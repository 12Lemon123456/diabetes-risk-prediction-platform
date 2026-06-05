from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.views.decorators.http import require_http_methods
from .forms import RegisterForm, ProfileEditForm

def register(request):
    if request.user.is_authenticated:
        return redirect('prediction:home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse('accounts:login') + '?registered=1')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['show_registered_message'] = self.request.GET.get('registered') == '1'
        return context

@require_http_methods(['GET', 'POST'])
def custom_logout(request):
    """支持 GET 的退出：点击「退出」链接后登出并跳转到登录页。"""
    logout(request)
    return redirect('accounts:login')


@login_required(login_url='/accounts/login/')
def profile_edit(request):
    user = request.user
    try:
        profile = user.profile
    except Exception:
        from .models import Profile
        profile = Profile.objects.create(user=user, role=Profile.ROLE_PATIENT)
    if request.method == 'POST':
        form = ProfileEditForm(request.POST)
        if form.is_valid():
            user.first_name = form.cleaned_data.get('first_name', '')
            user.last_name = form.cleaned_data.get('last_name', '')
            user.save()
            profile.id_number = form.cleaned_data.get('id_number', '')
            profile.phone = form.cleaned_data.get('phone', '')
            profile.gender = (form.cleaned_data.get('gender') or '').strip() or ''
            age_val = form.cleaned_data.get('age')
            profile.age = age_val if age_val is not None else None
            profile.save()
            return redirect('accounts:profile_edit')
    else:
        form = ProfileEditForm(initial={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'id_number': profile.id_number,
            'phone': profile.phone,
            'gender': profile.gender or '',
            'age': profile.age,
        })
    return render(request, 'accounts/profile_edit.html', {'form': form})
