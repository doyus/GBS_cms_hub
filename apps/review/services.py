from django.utils import timezone
from apps.content.models import Article, ReviewLog


class ReviewService:
    @staticmethod
    def approve(article, reviewer, comment=''):
        if article.status != 'pending':
            return False, '只有待审核状态的文章可以通过审核'
        
        ReviewLog.objects.create(
            article=article,
            reviewer=reviewer,
            action='approve',
            comment=comment
        )
        
        article.status = 'published'
        article.published_at = timezone.now()
        article.save()
        return True, '文章已通过审核并已发布'

    @staticmethod
    def reject(article, reviewer, comment=''):
        if article.status != 'pending':
            return False, '只有待审核状态的文章可以驳回'
        
        ReviewLog.objects.create(
            article=article,
            reviewer=reviewer,
            action='reject',
            comment=comment
        )
        
        article.status = 'rejected'
        article.save()
        return True, '文章已驳回'

    @staticmethod
    def get_pending_list(user=None):
        queryset = Article.objects.filter(status='pending')
        
        if user and hasattr(user, 'profile') and user.profile.is_dept_admin():
            if user.profile.department:
                dept_members = user.profile.department.members.values_list('user', flat=True)
                queryset = queryset.filter(author__in=dept_members)
        
        return queryset.select_related('author', 'category').order_by('created_at')
