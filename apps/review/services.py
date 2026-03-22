from django.utils import timezone
from apps.content.models import Article, ReviewLog


class ReviewService:
    @staticmethod
    def approve(article, reviewer, comment):
        ReviewLog.objects.create(
            article=article,
            reviewer=reviewer,
            action='approve',
            comment=comment
        )
        article.status = 'published'
        article.published_at = timezone.now()
        article.save()
        return article

    @staticmethod
    def reject(article, reviewer, comment):
        ReviewLog.objects.create(
            article=article,
            reviewer=reviewer,
            action='reject',
            comment=comment
        )
        article.status = 'rejected'
        article.save()
        return article

    @staticmethod
    def get_pending_list(user):
        queryset = Article.objects.filter(status='pending')
        
        if user.profile.is_dept_admin():
            if user.profile.department:
                dept_members = user.profile.department.members.values_list('user', flat=True)
                queryset = queryset.filter(author__in=dept_members)
        
        return queryset.select_related('author', 'category').order_by('created_at')