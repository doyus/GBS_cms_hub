from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import View, ListView, DetailView, CreateView
from django.db.models import Q
from django.utils import timezone

from .models import Category, Article, ArticleComment


class HomeView(ListView):
    template_name = 'content/home.html'
    context_object_name = 'articles'

    def get_filtered_queryset(self):
        """获取过滤后的查询集，不切片"""
        user = self.request.user
        queryset = Article.objects.filter(status='published')
        
        if user.is_authenticated:
            if user.profile.is_super_admin() or user.profile.is_reviewer():
                pass
            else:
                if user.profile.department:
                    dept_members = user.profile.department.members.values_list('user', flat=True)
                    queryset = queryset.filter(
                        Q(visibility__in=['public', 'internal']) |
                        Q(visibility='department', author__in=dept_members)
                    )
                else:
                    queryset = queryset.filter(visibility__in=['public', 'internal'])
        else:
            queryset = queryset.filter(visibility='public')
        
        return queryset.select_related('author', 'category').order_by('-is_pinned', '-published_at')

    def get_queryset(self):
        return self.get_filtered_queryset()[:10]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.filter(parent__isnull=True)
        # 获取置顶文章，从未切片的查询集中过滤
        context['pinned_articles'] = self.get_filtered_queryset().filter(is_pinned=True)[:5]
        return context


class ArticleListView(ListView):
    template_name = 'content/article_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        queryset = Article.objects.filter(status='published')
        
        if user.is_authenticated:
            if user.profile.is_super_admin() or user.profile.is_reviewer():
                pass
            else:
                if user.profile.department:
                    dept_members = user.profile.department.members.values_list('user', flat=True)
                    queryset = queryset.filter(
                        Q(visibility__in=['public', 'internal']) |
                        Q(visibility='department', author__in=dept_members)
                    )
                else:
                    queryset = queryset.filter(visibility__in=['public', 'internal'])
        else:
            queryset = queryset.filter(visibility='public')
        
        return queryset.select_related('author', 'category').order_by('-is_pinned', '-published_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.filter(parent__isnull=True)
        return context


class ArticleByCategoryView(ListView):
    template_name = 'content/article_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        user = self.request.user
        queryset = Article.objects.filter(status='published', category=self.category)
        
        if user.is_authenticated:
            if user.profile.is_super_admin() or user.profile.is_reviewer():
                pass
            else:
                if user.profile.department:
                    dept_members = user.profile.department.members.values_list('user', flat=True)
                    queryset = queryset.filter(
                        Q(visibility__in=['public', 'internal']) |
                        Q(visibility='department', author__in=dept_members)
                    )
                else:
                    queryset = queryset.filter(visibility__in=['public', 'internal'])
        else:
            queryset = queryset.filter(visibility='public')
        
        return queryset.select_related('author', 'category').order_by('-is_pinned', '-published_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.filter(parent__isnull=True)
        context['current_category'] = self.category
        return context


class ArticleDetailView(DetailView):
    template_name = 'content/article_detail.html'
    context_object_name = 'article'
    model = Article

    def get_queryset(self):
        return Article.objects.select_related('author', 'category')

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        
        if not self.object.can_view(request.user):
            messages.error(request, '您没有权限查看此文章')
            return redirect('home')
        
        if self.object.status == 'published':
            self.object.view_count += 1
            self.object.save(update_fields=['view_count'])
        
        context = self.get_context_data(object=self.object)
        return self.render_to_response(context)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        article = self.object
        context['comments'] = article.comments.filter(parent__isnull=True, status='normal').select_related('author')
        context['can_comment'] = article.allow_comments and article.status == 'published'
        return context


class AddCommentView(LoginRequiredMixin, CreateView):
    model = ArticleComment
    fields = ['content']
    template_name = 'content/article_detail.html'

    def dispatch(self, request, *args, **kwargs):
        self.article = get_object_or_404(Article, pk=kwargs['pk'])
        if not self.article.allow_comments or self.article.status != 'published':
            messages.error(request, '该文章不允许评论')
            return redirect('article_detail', pk=self.article.pk)
        if not self.article.can_view(request.user):
            messages.error(request, '您没有权限评论此文章')
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.article = self.article
        form.instance.author = self.request.user
        parent_id = self.request.POST.get('parent_id')
        if parent_id:
            form.instance.parent = ArticleComment.objects.filter(id=parent_id).first()
        messages.success(self.request, '评论已提交')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('article_detail', kwargs={'pk': self.article.pk})


class SearchView(ListView):
    template_name = 'content/search_results.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        user = self.request.user
        
        queryset = Article.objects.filter(status='published')
        
        if user.is_authenticated:
            if user.profile.is_super_admin() or user.profile.is_reviewer():
                pass
            else:
                if user.profile.department:
                    dept_members = user.profile.department.members.values_list('user', flat=True)
                    queryset = queryset.filter(
                        Q(visibility__in=['public', 'internal']) |
                        Q(visibility='department', author__in=dept_members)
                    )
                else:
                    queryset = queryset.filter(visibility__in=['public', 'internal'])
        else:
            queryset = queryset.filter(visibility='public')
        
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query) |
                Q(summary__icontains=query)
            )
        
        return queryset.select_related('author', 'category').order_by('-published_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        context['categories'] = Category.objects.filter(parent__isnull=True)
        return context
