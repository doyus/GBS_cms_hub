from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import PasswordChangeView as BasePasswordChangeView
from django.views.generic import View, CreateView, TemplateView, UpdateView, ListView
from django.db.models import Q

from .models import UserProfile, Department
from .forms import RegisterForm, ProfileForm
from apps.content.models import Article


class RegisterView(CreateView):
    template_name = 'accounts/register.html'
    form_class = RegisterForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, '注册成功，请登录')
        return response

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)


class LoginView(View):
    template_name = 'accounts/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = AuthenticationForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                if hasattr(user, 'profile') and user.profile.is_active:
                    login(request, user)
                    messages.success(request, f'欢迎回来，{username}！')
                    next_url = request.GET.get('next', 'home')
                    return redirect(next_url)
                else:
                    messages.error(request, '账号已被禁用')
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    def get(self, request):
        logout(request)
        messages.success(request, '已成功登出')
        return redirect('home')


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = self.request.user.profile
        return context


class ProfileEditView(LoginRequiredMixin, UpdateView):
    template_name = 'accounts/profile_edit.html'
    form_class = ProfileForm
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        return self.request.user.profile

    def form_valid(self, form):
        messages.success(self.request, '个人资料已更新')
        return super().form_valid(form)


class PasswordChangeView(LoginRequiredMixin, BasePasswordChangeView):
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('profile')

    def form_valid(self, form):
        messages.success(self.request, '密码已修改')
        return super().form_valid(form)


class MyArticlesView(LoginRequiredMixin, ListView):
    template_name = 'accounts/my_articles.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        status = self.request.GET.get('status', 'all')
        queryset = Article.objects.filter(author=self.request.user)
        if status != 'all':
            queryset = queryset.filter(status=status)
        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_status'] = self.request.GET.get('status', 'all')
        context['status_choices'] = Article.STATUS_CHOICES
        context['draft_count'] = Article.objects.filter(author=self.request.user, status='draft').count()
        context['pending_count'] = Article.objects.filter(author=self.request.user, status='pending').count()
        context['published_count'] = Article.objects.filter(author=self.request.user, status='published').count()
        context['rejected_count'] = Article.objects.filter(author=self.request.user, status='rejected').count()
        return context
