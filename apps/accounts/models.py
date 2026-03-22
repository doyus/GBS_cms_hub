from django.db import models
from django.contrib.auth.models import User


class Department(models.Model):
    name = models.CharField('部门名称', max_length=100)
    description = models.TextField('部门描述', blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name='上级部门',
        related_name='children'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '部门'
        verbose_name_plural = '部门'
        ordering = ['created_at']

    def __str__(self):
        return self.name

    def get_full_path(self):
        if self.parent:
            return f"{self.parent.get_full_path()} > {self.name}"
        return self.name


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('super_admin', '超级管理员'),
        ('dept_admin', '部门管理员'),
        ('editor', '编辑'),
        ('reviewer', '审核员'),
        ('visitor', '访客'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        verbose_name='用户',
        related_name='profile'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='所属部门',
        related_name='members'
    )
    position = models.CharField('职位', max_length=100, blank=True)
    phone = models.CharField('手机号', max_length=20, blank=True)
    avatar = models.URLField('头像URL', blank=True)
    role = models.CharField(
        '角色',
        max_length=20,
        choices=ROLE_CHOICES,
        default='visitor'
    )
    is_active = models.BooleanField('账号启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '用户资料'
        verbose_name_plural = '用户资料'

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

    def is_super_admin(self):
        return self.role == 'super_admin'

    def is_dept_admin(self):
        return self.role == 'dept_admin'

    def is_editor(self):
        return self.role == 'editor'

    def is_reviewer(self):
        return self.role == 'reviewer'

    def is_visitor(self):
        return self.role == 'visitor'

    def can_create_article(self):
        return self.role in ['super_admin', 'dept_admin', 'editor']

    def can_review_article(self):
        return self.role in ['super_admin', 'dept_admin', 'reviewer']

    def can_manage_users(self):
        return self.role == 'super_admin'

    def can_manage_department_users(self):
        return self.role in ['super_admin', 'dept_admin']

    def can_manage_departments(self):
        return self.role in ['super_admin', 'dept_admin']

    def can_manage_categories(self):
        return self.role == 'super_admin'

    def can_manage_comments(self):
        return self.role == 'super_admin'
