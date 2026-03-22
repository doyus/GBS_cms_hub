from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.views.generic import View, ListView, CreateView, UpdateView, DeleteView
from django.db.models import Q

from apps.core.permissions import CanCreateArticleMixin
from .models import Category, Article
from .forms import ArticleForm
from .services import ArticleService


class DashboardView(CanCreateArticleMixin, ListView):
    template_name = 'content/dashboard.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        queryset = Article.objects.filter(author=user)
        status = self.request.GET.get('status', 'all')
        if status != 'all':
            queryset = queryset.filter(status=status)
        return queryset.select_related('category').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['draft_count'] = Article.objects.filter(author=user, status='draft').count()
        context['pending_count'] = Article.objects.filter(author=user, status='pending').count()
        context['published_count'] = Article.objects.filter(author=user, status='published').count()
        context['rejected_count'] = Article.objects.filter(author=user, status='rejected').count()
        context['current_status'] = self.request.GET.get('status', 'all')
        return context


class ArticleCreateView(CanCreateArticleMixin, CreateView):
    template_name = 'content/article_form.html'
    form_class = ArticleForm
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, '文章已创建')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['action'] = 'create'
        return context


class ArticleUpdateView(CanCreateArticleMixin, UpdateView):
    template_name = 'content/article_form.html'
    form_class = ArticleForm

    def get_queryset(self):
        return Article.objects.filter(author=self.request.user)

    def get_success_url(self):
        return reverse_lazy('dashboard')

    def form_valid(self, form):
        messages.success(self.request, '文章已更新')
        return super().form_valid(form)

    def dispatch(self, request, *args, **kwargs):
        article = self.get_object()
        if article.status in ['pending', 'published']:
            messages.error(request, '该状态的文章不可编辑')
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['action'] = 'edit'
        return context


class ArticleDeleteView(CanCreateArticleMixin, DeleteView):
    template_name = 'content/article_confirm_delete.html'
    success_url = reverse_lazy('dashboard')

    def get_queryset(self):
        return Article.objects.filter(author=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, '文章已删除')
        return super().delete(request, *args, **kwargs)


class ArticleSubmitView(CanCreateArticleMixin, View):
    def post(self, request, pk):
        article = get_object_or_404(Article, pk=pk, author=request.user)
        success, message = ArticleService.submit_for_review(article)
        if success:
            messages.success(request, message)
        else:
            messages.error(request, message)
        return redirect('dashboard')
