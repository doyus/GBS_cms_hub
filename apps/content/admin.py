from django.contrib import admin
from .models import Category, Article, ReviewLog, ArticleComment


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
    list_display = ['article', 'author', 'content_preview', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['content', 'author__username', 'article__title']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = '内容预览'
