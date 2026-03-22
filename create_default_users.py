#!/usr/bin/env python
"""
创建默认用户脚本
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cms_hub.settings')
django.setup()

from django.contrib.auth.models import User
from apps.accounts.models import UserProfile, Department
from apps.content.models import Category


def create_default_data():
    print("开始创建默认数据...")
    
    # 创建部门
    dept_tech, _ = Department.objects.get_or_create(
        name='技术部',
        defaults={'description': '负责技术开发和维护'}
    )
    dept_marketing, _ = Department.objects.get_or_create(
        name='市场部',
        defaults={'description': '负责市场推广和运营'}
    )
    dept_hr, _ = Department.objects.get_or_create(
        name='人事部',
        defaults={'description': '负责人力资源管理'}
    )
    print(f"✓ 部门创建完成")
    
    # 创建分类
    cat_news, _ = Category.objects.get_or_create(
        name='公司新闻',
        slug='news',
        defaults={'visibility': 'public'}
    )
    cat_notice, _ = Category.objects.get_or_create(
        name='通知公告',
        slug='notice',
        defaults={'visibility': 'internal'}
    )
    cat_knowledge, _ = Category.objects.get_or_create(
        name='知识分享',
        slug='knowledge',
        defaults={'visibility': 'public'}
    )
    print(f"✓ 分类创建完成")
    
    # 创建超级管理员
    super_admin, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'first_name': '超级管理员',
            'email': 'admin@example.com',
            'is_staff': True,
            'is_superuser': True
        }
    )
    if created:
        super_admin.set_password('admin123')
        super_admin.save()
        super_admin.profile.role = 'super_admin'
        super_admin.profile.department = dept_tech
        super_admin.profile.position = '技术总监'
        super_admin.profile.is_active = True
        super_admin.profile.save()
        print(f"✓ 超级管理员创建完成: admin / admin123")
    else:
        print(f"✓ 超级管理员已存在: admin / admin123")
    
    # 创建部门管理员
    dept_admin, created = User.objects.get_or_create(
        username='deptadmin',
        defaults={
            'first_name': '部门管理员',
            'email': 'deptadmin@example.com'
        }
    )
    if created:
        dept_admin.set_password('deptadmin123')
        dept_admin.save()
        dept_admin.profile.role = 'dept_admin'
        dept_admin.profile.department = dept_marketing
        dept_admin.profile.position = '市场经理'
        dept_admin.profile.is_active = True
        dept_admin.profile.save()
        print(f"✓ 部门管理员创建完成: deptadmin / deptadmin123")
    else:
        print(f"✓ 部门管理员已存在: deptadmin / deptadmin123")
    
    # 创建编辑
    editor, created = User.objects.get_or_create(
        username='editor',
        defaults={
            'first_name': '编辑',
            'email': 'editor@example.com'
        }
    )
    if created:
        editor.set_password('editor123')
        editor.save()
        editor.profile.role = 'editor'
        editor.profile.department = dept_tech
        editor.profile.position = '内容编辑'
        editor.profile.is_active = True
        editor.profile.save()
        print(f"✓ 编辑创建完成: editor / editor123")
    else:
        print(f"✓ 编辑已存在: editor / editor123")
    
    # 创建审核员
    reviewer, created = User.objects.get_or_create(
        username='reviewer',
        defaults={
            'first_name': '审核员',
            'email': 'reviewer@example.com'
        }
    )
    if created:
        reviewer.set_password('reviewer123')
        reviewer.save()
        reviewer.profile.role = 'reviewer'
        reviewer.profile.department = dept_hr
        reviewer.profile.position = '内容审核'
        reviewer.profile.is_active = True
        reviewer.profile.save()
        print(f"✓ 审核员创建完成: reviewer / reviewer123")
    else:
        print(f"✓ 审核员已存在: reviewer / reviewer123")
    
    # 创建访客
    visitor, created = User.objects.get_or_create(
        username='visitor',
        defaults={
            'first_name': '访客',
            'email': 'visitor@example.com'
        }
    )
    if created:
        visitor.set_password('visitor123')
        visitor.save()
        visitor.profile.role = 'visitor'
        visitor.profile.department = None
        visitor.profile.position = '访客'
        visitor.profile.is_active = True
        visitor.profile.save()
        print(f"✓ 访客创建完成: visitor / visitor123")
    else:
        print(f"✓ 访客已存在: visitor / visitor123")
    
    print("\n" + "="*50)
    print("默认用户创建完成！")
    print("="*50)
    print("\n【登录信息】")
    print("-"*50)
    print("超级管理员: admin / admin123")
    print("部门管理员: deptadmin / deptadmin123")
    print("编辑:       editor / editor123")
    print("审核员:     reviewer / reviewer123")
    print("访客:       visitor / visitor123")
    print("-"*50)


if __name__ == '__main__':
    create_default_data()
