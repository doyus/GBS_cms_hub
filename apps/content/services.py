from django.utils import timezone
from .models import Article


class ArticleService:
    @staticmethod
    def create_article(author, **kwargs):
        article = Article.objects.create(
            author=author,
            **kwargs
        )
        return article

    @staticmethod
    def submit_for_review(article):
        if article.status == 'draft':
            article.status = 'pending'
            article.save()
            return True
        return False

    @staticmethod
    def publish_article(article):
        article.status = 'published'
        article.published_at = timezone.now()
        article.save()
        return article

    @staticmethod
    def reject_article(article):
        article.status = 'rejected'
        article.save()
        return article