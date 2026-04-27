from django.contrib import admin
from .models import Category, Article, ReviewLog, ArticleComment, CommentLike, CommentNotification


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent', 'visibility', 'created_at']
    list_filter = ['visibility', 'parent']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ['name']}


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'status', 'visibility', 'is_pinned', 'view_count', 'created_at']
    list_filter = ['status', 'visibility', 'category', 'is_pinned']
    search_fields = ['title', 'content', 'summary']
    date_hierarchy = 'created_at'


@admin.register(ReviewLog)
class ReviewLogAdmin(admin.ModelAdmin):
    list_display = ['article', 'reviewer', 'action', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['article__title', 'comment']


@admin.register(ArticleComment)
class ArticleCommentAdmin(admin.ModelAdmin):
    list_display = ['article', 'author', 'content_preview', 'level', 'like_count', 'status', 'created_at']
    list_filter = ['status', 'level', 'created_at']
    search_fields = ['content', 'author__username', 'article__title']
    readonly_fields = ['level', 'root_comment', 'like_count']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = '内容预览'


@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'comment_preview', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'comment__content']
    date_hierarchy = 'created_at'

    def comment_preview(self, obj):
        return obj.comment.content[:50] + '...' if len(obj.comment.content) > 50 else obj.comment.content
    comment_preview.short_description = '评论'


@admin.register(CommentNotification)
class CommentNotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'sender', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['recipient__username', 'sender__username', 'comment__content']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']
