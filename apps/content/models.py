from django.db import models
from django.contrib.auth.models import User
from apps.accounts.models import Department


class Category(models.Model):
    VISIBILITY_CHOICES = [
        ('public', '公开'),
        ('internal', '仅内部'),
        ('department', '指定部门'),
    ]

    name = models.CharField('分类名称', max_length=100)
    slug = models.SlugField('URL标识', unique=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name='父分类',
        related_name='children'
    )
    visibility = models.CharField(
        '可见范围',
        max_length=20,
        choices=VISIBILITY_CHOICES,
        default='public'
    )
    allowed_departments = models.ManyToManyField(
        Department,
        blank=True,
        verbose_name='可见部门',
        related_name='allowed_categories'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '内容分类'
        verbose_name_plural = '内容分类'
        ordering = ['created_at']

    def __str__(self):
        return self.name

    def get_full_path(self):
        if self.parent:
            return f"{self.parent.get_full_path()} > {self.name}"
        return self.name


class Article(models.Model):
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('pending', '待审核'),
        ('published', '已发布'),
        ('rejected', '已驳回'),
        ('archived', '已下架'),
    ]

    VISIBILITY_CHOICES = [
        ('public', '公开'),
        ('internal', '仅内部'),
        ('department', '仅本部门'),
    ]

    title = models.CharField('标题', max_length=200)
    content = models.TextField('正文')
    summary = models.TextField('摘要', blank=True)
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='作者',
        related_name='articles'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='所属分类',
        related_name='articles'
    )
    status = models.CharField(
        '状态',
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    visibility = models.CharField(
        '可见范围',
        max_length=20,
        choices=VISIBILITY_CHOICES,
        default='public'
    )
    is_pinned = models.BooleanField('置顶', default=False)
    allow_comments = models.BooleanField('允许评论', default=True)
    view_count = models.PositiveIntegerField('浏览数', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    published_at = models.DateTimeField('发布时间', null=True, blank=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '文章'
        verbose_name_plural = '文章'
        ordering = ['-is_pinned', '-published_at', '-created_at']

    def __str__(self):
        return self.title

    def can_view(self, user):
        if self.status != 'published':
            if not user.is_authenticated:
                return False
            if user == self.author or user.profile.can_review_article():
                return True
            return False

        if self.visibility == 'public':
            return True

        if not user.is_authenticated:
            return False

        if self.visibility == 'internal':
            return True

        if self.visibility == 'department':
            if user.profile.department and self.author.profile.department:
                return user.profile.department == self.author.profile.department
            return False

        return False

    def get_latest_rejection_log(self):
        return self.review_logs.filter(action='reject').order_by('-created_at').first()


class ReviewLog(models.Model):
    ACTION_CHOICES = [
        ('approve', '通过'),
        ('reject', '驳回'),
    ]

    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        verbose_name='文章',
        related_name='review_logs'
    )
    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='审核人',
        related_name='review_logs'
    )
    action = models.CharField('操作', max_length=20, choices=ACTION_CHOICES)
    comment = models.TextField('审核意见')
    created_at = models.DateTimeField('审核时间', auto_now_add=True)

    class Meta:
        verbose_name = '审核日志'
        verbose_name_plural = '审核日志'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.article.title} - {self.get_action_display()}"


class ArticleComment(models.Model):
    MAX_NESTING_LEVEL = 5
    
    STATUS_CHOICES = [
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已驳回'),
        ('blocked', '已屏蔽'),
    ]

    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        verbose_name='文章',
        related_name='comments'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='作者',
        related_name='comments'
    )
    content = models.TextField('内容')
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name='父评论',
        related_name='replies'
    )
    root_comment = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name='根评论',
        related_name='all_replies'
    )
    level = models.PositiveSmallIntegerField('嵌套层级', default=0)
    like_count = models.PositiveIntegerField('点赞数', default=0)
    last_reply_at = models.DateTimeField('最后回复时间', null=True, blank=True)
    reply_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='回复对象',
        related_name='replied_comments'
    )
    status = models.CharField(
        '状态',
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '评论'
        verbose_name_plural = '评论'
        ordering = ['-last_reply_at', '-created_at']

    def __str__(self):
        return f"{self.author.username}: {self.content[:50]}"

    def get_nesting_level(self):
        if not self.parent:
            return 0
        return self.parent.get_nesting_level() + 1

    def can_add_reply(self):
        return self.level < self.MAX_NESTING_LEVEL - 1

    def update_last_reply_time(self):
        from django.utils import timezone
        current_time = timezone.now()
        
        if self.root_comment:
            self.root_comment.last_reply_at = current_time
            self.root_comment.save(update_fields=['last_reply_at'])
        else:
            self.last_reply_at = current_time
            self.save(update_fields=['last_reply_at'])

    def get_ancestors(self):
        ancestors = []
        current = self.parent
        while current:
            ancestors.append(current)
            current = current.parent
        return ancestors[::-1]


class CommentLike(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='用户',
        related_name='comment_likes'
    )
    comment = models.ForeignKey(
        ArticleComment,
        on_delete=models.CASCADE,
        verbose_name='评论',
        related_name='likes'
    )
    created_at = models.DateTimeField('点赞时间', auto_now_add=True)

    class Meta:
        verbose_name = '评论点赞'
        verbose_name_plural = '评论点赞'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['user', 'comment'], name='unique_comment_like')
        ]

    def __str__(self):
        return f"{self.user.username} 点赞了 {self.comment.author.username} 的评论"


class CommentNotification(models.Model):
    TYPE_CHOICES = [
        ('reply', '回复通知'),
        ('like', '点赞通知'),
    ]

    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='接收用户',
        related_name='comment_notifications'
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='发送用户',
        related_name='sent_comment_notifications'
    )
    comment = models.ForeignKey(
        ArticleComment,
        on_delete=models.CASCADE,
        verbose_name='相关评论',
        related_name='notifications'
    )
    notification_type = models.CharField(
        '通知类型',
        max_length=20,
        choices=TYPE_CHOICES,
        default='reply'
    )
    is_read = models.BooleanField('是否已读', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '评论通知'
        verbose_name_plural = '评论通知'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sender.username} {self.get_notification_type_display()} 给 {self.recipient.username}"

    def mark_as_read(self):
        self.is_read = True
        self.save(update_fields=['is_read'])
