from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.models import User
from django.views.generic import View, TemplateView, ListView, CreateView, UpdateView, DeleteView
from django.db.models import Q

from apps.core.permissions import (
    CanManageUsersMixin, CanManageDepartmentsMixin,
    CanManageCategoriesMixin, CanManageCommentsMixin
)
from apps.accounts.models import UserProfile, Department
from apps.content.models import Category, Article, ArticleComment
from .forms import UserEditForm, DepartmentForm, CategoryForm


class AdminDashboardView(CanManageUsersMixin, TemplateView):
    template_name = 'admin_panel/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_count'] = User.objects.count()
        context['article_count'] = Article.objects.count()
        context['published_count'] = Article.objects.filter(status='published').count()
        context['pending_count'] = Article.objects.filter(status='pending').count()
        context['department_count'] = Department.objects.count()
        context['category_count'] = Category.objects.count()
        context['comment_count'] = ArticleComment.objects.count()
        return context


class UserListView(CanManageUsersMixin, ListView):
    template_name = 'admin_panel/user_list.html'
    context_object_name = 'users'
    paginate_by = 20

    def get_queryset(self):
        queryset = User.objects.select_related('profile').all()
        search = self.request.GET.get('search', '')
        role = self.request.GET.get('role', '')
        
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(first_name__icontains=search) |
                Q(email__icontains=search)
            )
        
        if role:
            queryset = queryset.filter(profile__role=role)
        
        return queryset.order_by('-date_joined')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        context['current_role'] = self.request.GET.get('role', '')
        context['role_choices'] = UserProfile.ROLE_CHOICES
        return context


class UserEditView(CanManageUsersMixin, UpdateView):
    template_name = 'admin_panel/user_form.html'
    form_class = UserEditForm
    model = UserProfile
    success_url = reverse_lazy('admin_user_list')

    def get_object(self, queryset=None):
        user = get_object_or_404(User, pk=self.kwargs['pk'])
        return user.profile

    def form_valid(self, form):
        messages.success(self.request, '用户信息已更新')
        return super().form_valid(form)


class UserToggleView(CanManageUsersMixin, View):
    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            messages.error(request, '不能禁用自己的账号')
        else:
            user.profile.is_active = not user.profile.is_active
            user.profile.save()
            status = '启用' if user.profile.is_active else '禁用'
            messages.success(request, f'账号已{status}')
        return redirect('admin_user_list')


class DepartmentListView(CanManageDepartmentsMixin, ListView):
    template_name = 'admin_panel/department_list.html'
    context_object_name = 'departments'

    def get_queryset(self):
        user = self.request.user
        queryset = Department.objects.select_related('parent')
        
        if user.profile.is_dept_admin() and not user.profile.is_super_admin():
            if user.profile.department:
                queryset = queryset.filter(
                    Q(id=user.profile.department.id) |
                    Q(parent=user.profile.department)
                )
        
        return queryset.order_by('created_at')


class DepartmentCreateView(CanManageDepartmentsMixin, CreateView):
    template_name = 'admin_panel/department_form.html'
    form_class = DepartmentForm
    success_url = reverse_lazy('admin_department_list')

    def form_valid(self, form):
        messages.success(self.request, '部门已创建')
        return super().form_valid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class DepartmentUpdateView(CanManageDepartmentsMixin, UpdateView):
    template_name = 'admin_panel/department_form.html'
    form_class = DepartmentForm
    success_url = reverse_lazy('admin_department_list')

    def get_queryset(self):
        user = self.request.user
        queryset = Department.objects.all()
        
        if user.profile.is_dept_admin() and not user.profile.is_super_admin():
            if user.profile.department:
                queryset = queryset.filter(
                    Q(id=user.profile.department.id) |
                    Q(parent=user.profile.department)
                )
        
        return queryset

    def form_valid(self, form):
        messages.success(self.request, '部门已更新')
        return super().form_valid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class DepartmentDeleteView(CanManageDepartmentsMixin, DeleteView):
    template_name = 'admin_panel/department_confirm_delete.html'
    success_url = reverse_lazy('admin_department_list')

    def get_queryset(self):
        user = self.request.user
        queryset = Department.objects.all()
        
        if user.profile.is_dept_admin() and not user.profile.is_super_admin():
            if user.profile.department:
                queryset = queryset.filter(parent=user.profile.department)
        
        return queryset

    def delete(self, request, *args, **kwargs):
        messages.success(request, '部门已删除')
        return super().delete(request, *args, **kwargs)


class CategoryListView(CanManageCategoriesMixin, ListView):
    template_name = 'admin_panel/category_list.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return Category.objects.select_related('parent').order_by('created_at')


class CategoryCreateView(CanManageCategoriesMixin, CreateView):
    template_name = 'admin_panel/category_form.html'
    form_class = CategoryForm
    success_url = reverse_lazy('admin_category_list')

    def form_valid(self, form):
        messages.success(self.request, '分类已创建')
        return super().form_valid(form)


class CategoryUpdateView(CanManageCategoriesMixin, UpdateView):
    template_name = 'admin_panel/category_form.html'
    form_class = CategoryForm
    success_url = reverse_lazy('admin_category_list')

    def form_valid(self, form):
        messages.success(self.request, '分类已更新')
        return super().form_valid(form)


class CategoryDeleteView(CanManageCategoriesMixin, DeleteView):
    template_name = 'admin_panel/category_confirm_delete.html'
    success_url = reverse_lazy('admin_category_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, '分类已删除')
        return super().delete(request, *args, **kwargs)


class CommentListView(CanManageCommentsMixin, ListView):
    template_name = 'admin_panel/comment_list.html'
    context_object_name = 'comments'
    paginate_by = 20

    def get_queryset(self):
        queryset = ArticleComment.objects.select_related('article', 'author', 'parent', 'reply_to').order_by('-created_at')
        status = self.request.GET.get('status', '')
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_status'] = self.request.GET.get('status', '')
        context['status_choices'] = ArticleComment.STATUS_CHOICES
        context['pending_count'] = ArticleComment.objects.filter(status='pending').count()
        context['approved_count'] = ArticleComment.objects.filter(status='approved').count()
        context['rejected_count'] = ArticleComment.objects.filter(status='rejected').count()
        context['blocked_count'] = ArticleComment.objects.filter(status='blocked').count()
        return context


class CommentApproveView(CanManageCommentsMixin, View):
    def post(self, request, pk):
        comment = get_object_or_404(ArticleComment, pk=pk)
        comment.status = 'approved'
        comment.save()
        messages.success(request, '评论已通过审核')
        return redirect('admin_comment_list')


class CommentRejectView(CanManageCommentsMixin, View):
    def post(self, request, pk):
        comment = get_object_or_404(ArticleComment, pk=pk)
        comment.status = 'rejected'
        comment.save()
        messages.success(request, '评论已驳回')
        return redirect('admin_comment_list')


class CommentToggleView(CanManageCommentsMixin, View):
    def post(self, request, pk):
        comment = get_object_or_404(ArticleComment, pk=pk)
        if comment.status == 'blocked':
            comment.status = 'approved'
            messages.success(request, '评论已恢复')
        else:
            comment.status = 'blocked'
            messages.success(request, '评论已屏蔽')
        comment.save()
        return redirect('admin_comment_list')
