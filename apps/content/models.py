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
    STATUS_CHOICES = [
        ('normal', '正常'),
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
    status = models.CharField(
        '状态',
        max_length=20,
        choices=STATUS_CHOICES,
        default='normal'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '评论'
        verbose_name_plural = '评论'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username}: {self.content[:50]}"
