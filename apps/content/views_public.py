from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import View, ListView, DetailView, CreateView
from django.db.models import Q, Count
from django.utils import timezone
from django.http import JsonResponse

from .models import Category, Article, ArticleComment, CommentLike, CommentNotification


class HomeView(ListView):
    template_name = 'content/home.html'
    context_object_name = 'articles'

    def get_filtered_queryset(self):
        """获取过滤后的查询集，不切片"""
        user = self.request.user
        queryset = Article.objects.filter(status='published')
        
        if user.is_authenticated:
            # 根据用户角色判断可见范围
            if user.profile.is_super_admin() or user.profile.is_reviewer():
                # 超级管理员和审核员可以看所有文章
                pass
            elif user.profile.is_dept_admin() or user.profile.is_editor():
                # 部门管理员和编辑可以看公开和内部文章
                queryset = queryset.filter(visibility__in=['public', 'internal'])
            else:
                # 访客只能看公开文章
                queryset = queryset.filter(visibility='public')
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
            elif user.profile.is_dept_admin() or user.profile.is_editor():
                queryset = queryset.filter(visibility__in=['public', 'internal'])
            else:
                queryset = queryset.filter(visibility='public')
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
            if user.profile.visibility == 'internal':
                queryset = queryset.filter(visibility__in=['public', 'internal'])
            elif user.profile.visibility == 'department':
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
        user = self.request.user
        
        root_comments = article.comments.filter(
            parent__isnull=True,
            status='approved'
        ).select_related('author').prefetch_related('replies')
        
        comments_with_replies = []
        for root_comment in root_comments:
            replies = self.get_all_replies(root_comment, user)
            comments_with_replies.append({
                'comment': root_comment,
                'replies': replies,
                'has_liked': user.is_authenticated and root_comment.likes.filter(user=user).exists()
            })
        
        context['comments'] = comments_with_replies
        context['can_comment'] = article.allow_comments and article.status == 'published'
        context['max_nesting_level'] = ArticleComment.MAX_NESTING_LEVEL
        
        if user.is_authenticated:
            context['unread_notifications'] = CommentNotification.objects.filter(
                recipient=user,
                is_read=False
            ).count()
        
        return context
    
    def get_all_replies(self, parent_comment, user):
        replies = []
        for reply in parent_comment.replies.filter(status='approved').select_related('author', 'reply_to').order_by('created_at'):
            replies.append({
                'comment': reply,
                'replies': self.get_all_replies(reply, user) if reply.can_add_reply() else [],
                'has_liked': user.is_authenticated and reply.likes.filter(user=user).exists()
            })
        return replies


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
        reply_to_id = self.request.POST.get('reply_to_id')
        
        if parent_id:
            parent_comment = get_object_or_404(ArticleComment, id=parent_id)
            
            if not parent_comment.can_add_reply():
                messages.error(self.request, '已达到最大嵌套层级，无法继续回复')
                return redirect('article_detail', pk=self.article.pk)
            
            form.instance.parent = parent_comment
            form.instance.level = parent_comment.level + 1
            form.instance.root_comment = parent_comment.root_comment if parent_comment.root_comment else parent_comment
            
            if reply_to_id:
                from django.contrib.auth.models import User
                reply_to_user = User.objects.filter(id=reply_to_id).first()
                if reply_to_user:
                    form.instance.reply_to = reply_to_user
            elif parent_comment.author != self.request.user:
                form.instance.reply_to = parent_comment.author
        else:
            form.instance.level = 0
            form.instance.root_comment = None
        
        if form.instance.level == 0:
            form.instance.last_reply_at = timezone.now()
        
        messages.success(self.request, '评论已提交，等待审核')
        response = super().form_valid(form)
        
        if form.instance.parent and form.instance.reply_to:
            if form.instance.reply_to != self.request.user:
                CommentNotification.objects.create(
                    recipient=form.instance.reply_to,
                    sender=self.request.user,
                    comment=form.instance,
                    notification_type='reply'
                )
        
        if form.instance.root_comment:
            form.instance.root_comment.update_last_reply_time()
        elif form.instance.parent is None:
            form.instance.last_reply_at = timezone.now()
            form.instance.save(update_fields=['last_reply_at'])
        
        return response

    def get_success_url(self):
        return reverse_lazy('article_detail', kwargs={'pk': self.article.pk})


class LikeCommentView(LoginRequiredMixin, View):
    def post(self, request, pk):
        comment = get_object_or_404(ArticleComment, pk=pk)
        user = request.user
        
        existing_like = CommentLike.objects.filter(user=user, comment=comment).first()
        
        if existing_like:
            existing_like.delete()
            comment.like_count = max(0, comment.like_count - 1)
            comment.save(update_fields=['like_count'])
            is_liked = False
        else:
            CommentLike.objects.create(user=user, comment=comment)
            comment.like_count += 1
            comment.save(update_fields=['like_count'])
            is_liked = True
            
            if comment.author != user:
                CommentNotification.objects.create(
                    recipient=comment.author,
                    sender=user,
                    comment=comment,
                    notification_type='like'
                )
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'is_liked': is_liked,
                'like_count': comment.like_count
            })
        
        return redirect('article_detail', pk=comment.article.pk)


class MarkNotificationReadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        notification = get_object_or_404(CommentNotification, pk=pk, recipient=request.user)
        notification.mark_as_read()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        
        return redirect('article_detail', pk=notification.comment.article.pk)


class MarkAllNotificationsReadView(LoginRequiredMixin, View):
    def post(self, request):
        CommentNotification.objects.filter(
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        
        return redirect(request.META.get('HTTP_REFERER', 'home'))


class SearchView(ListView):
    template_name = 'content/search_results.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        user = self.request.user
        
        queryset = Article.objects.filter(status='published')
        
        if user.is_authenticated:
            if user.profile.visibility == 'internal':
                queryset = queryset.filter(visibility__in=['public', 'internal'])
            elif user.profile.visibility == 'department':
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
