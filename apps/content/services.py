from django.utils import timezone
from apps.content.models import Article


class ArticleService:
    @staticmethod
    def create_article(author, title, content, category=None, summary='', visibility='public'):
        article = Article.objects.create(
            author=author,
            title=title,
            content=content,
            category=category,
            summary=summary,
            visibility=visibility,
            status='draft'
        )
        return article

    @staticmethod
    def submit_for_review(article):
        if article.status != 'draft':
            return False, '只有草稿状态的文章可以提交审核'
        article.status = 'pending'
        article.save()
        return True, '文章已提交审核'

    @staticmethod
    def publish_article(article):
        if article.status != 'pending':
            return False, '只有待审核状态的文章可以发布'
        article.status = 'published'
        article.published_at = timezone.now()
        article.save()
        return True, '文章已发布'

    @staticmethod
    def reject_article(article):
        if article.status != 'pending':
            return False, '只有待审核状态的文章可以驳回'
        article.status = 'rejected'
        article.save()
        return True, '文章已驳回'
