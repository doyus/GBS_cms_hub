from django.utils import timezone
from django.db import transaction

from .models import Article


class ArticleService:
    @staticmethod
    def create_article(user, form_data):
        article = Article.objects.create(
            author=user,
            title=form_data.get('title'),
            content=form_data.get('content'),
            summary=form_data.get('summary', ''),
            category=form_data.get('category'),
            visibility=form_data.get('visibility', 'public'),
            is_pinned=form_data.get('is_pinned', False),
            allow_comments=form_data.get('allow_comments', True),
            status='draft'
        )
        return article

    @staticmethod
    def submit_for_review(user, article_id):
        try:
            article = Article.objects.get(pk=article_id, author=user)
            if article.status != 'draft':
                raise ValueError('只有草稿状态的文章可以提交审核')
            article.status = 'pending'
            article.save()
            return article
        except Article.DoesNotExist:
            raise ValueError('文章不存在或无权限')

    @staticmethod
    def publish_article(article):
        if article.status != 'pending':
            raise ValueError('只有待审核状态的文章可以发布')
        article.status = 'published'
        article.published_at = timezone.now()
        article.save()
        return article

    @staticmethod
    def reject_article(article):
        if article.status != 'pending':
            raise ValueError('只有待审核状态的文章可以驳回')
        article.status = 'rejected'
        article.save()
        return article
