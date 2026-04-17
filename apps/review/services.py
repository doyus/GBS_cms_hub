from apps.content.models import Article, ReviewLog


class ReviewService:
    @staticmethod
    def approve(reviewer, article, comment):
        if article.status != 'pending':
            raise ValueError('只有待审核状态的文章可以通过')
        
        ReviewLog.objects.create(
            article=article,
            reviewer=reviewer,
            action='approve',
            comment=comment
        )
        
        article.status = 'published'
        article.save()
        return article

    @staticmethod
    def reject(reviewer, article, comment):
        if article.status != 'pending':
            raise ValueError('只有待审核状态的文章可以驳回')
        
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
