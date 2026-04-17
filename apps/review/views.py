from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.views.generic import ListView, DetailView, View
from django.utils import timezone

from apps.core.permissions import CanReviewArticleMixin
from apps.content.models import Article, ReviewLog
from .forms import ReviewForm
from .services import ReviewService


class ReviewDashboardView(CanReviewArticleMixin, ListView):
    template_name = 'review/dashboard.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        return ReviewService.get_pending_list(self.request.user)


class ReviewArticleView(CanReviewArticleMixin, View):
    template_name = 'review/review_article.html'

    def get(self, request, pk):
        article = get_object_or_404(Article, pk=pk, status='pending')
        
        if request.user.profile.is_dept_admin():
            if request.user.profile.department:
                dept_members = request.user.profile.department.members.values_list('user', flat=True)
                if article.author not in dept_members:
                    messages.error(request, '您没有权限审核此文章')
                    return redirect('review_dashboard')
        
        form = ReviewForm()
        return render(request, self.template_name, {
            'article': article,
            'form': form
        })

    def post(self, request, pk):
        article = get_object_or_404(Article, pk=pk, status='pending')
        
        if request.user.profile.is_dept_admin():
            if request.user.profile.department:
                dept_members = request.user.profile.department.members.values_list('user', flat=True)
                if article.author not in dept_members:
                    messages.error(request, '您没有权限审核此文章')
                    return redirect('review_dashboard')
        
        form = ReviewForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['action']
            comment = form.cleaned_data['comment']
            
            try:
                if action == 'approve':
                    ReviewService.approve(request.user, article, comment)
                    messages.success(request, '文章已通过审核并已发布')
                else:
                    ReviewService.reject(request.user, article, comment)
                    messages.success(request, '文章已驳回')
                return redirect('review_dashboard')
            except ValueError as e:
                messages.error(request, str(e))
        
        return render(request, self.template_name, {
            'article': article,
            'form': form
        })


class ReviewLogListView(CanReviewArticleMixin, ListView):
    template_name = 'review/log_list.html'
    context_object_name = 'logs'
    paginate_by = 20

    def get_queryset(self):
        user = self.request.user
        queryset = ReviewLog.objects.all()
        
        if user.profile.is_reviewer():
            queryset = queryset.filter(reviewer=user)
        elif user.profile.is_dept_admin():
            if user.profile.department:
                dept_members = user.profile.department.members.values_list('user', flat=True)
                queryset = queryset.filter(article__author__in=dept_members)
        
        return queryset.select_related('article', 'reviewer').order_by('-created_at')
