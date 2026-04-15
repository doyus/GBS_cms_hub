# GBS CMS Hub 内容管理系统

基于 Django 的企业级内容管理系统，支持多角色权限管理、文章发布审核流程。

## 功能特性

- 多角色权限管理（超级管理员、部门管理员、编辑、审核员、访客）
- 文章发布与审核流程
- 部门与分类管理
- 用户注册与登录
- Django Admin 后台管理

## 环境要求

- Python 3.8+
- Django 4.2.13
- Pillow 10.3.0

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 数据库迁移（首次启动需要）

```bash
python manage.py migrate
```

### 3. 创建默认数据（推荐）

运行脚本创建默认部门、分类和用户账号：

```bash
python create_default_users.py
```

### 4. 创建超级管理员（可选）

如果需要自定义超级管理员账号：

```bash
python manage.py createsuperuser
```

### 5. 启动开发服务器

```bash
python manage.py runserver
```

启动后访问：
- 前台首页：http://127.0.0.1:8000/
- 后台管理：http://127.0.0.1:8000/admin/

## 默认账号

运行 `python create_default_users.py` 后会创建以下默认账号：

| 用户名 | 密码 | 角色 | 部门 | 职位 |
|--------|------|------|------|------|
| admin | admin123 | 超级管理员 | 技术部 | 技术总监 |
| deptadmin | deptadmin123 | 部门管理员 | 市场部 | 市场经理 |
| editor | editor123 | 编辑 | 技术部 | 内容编辑 |
| reviewer | reviewer123 | 审核员 | 人事部 | 内容审核 |
| visitor | visitor123 | 访客 | - | 访客 |

**注意**：默认密码仅用于开发环境，生产环境请务必修改！

## 角色权限说明

系统定义了5种角色，各角色权限如下：

### 角色列表

| 角色 | 角色代码 | 说明 |
|------|----------|------|
| 超级管理员 | super_admin | 拥有所有权限 |
| 部门管理员 | dept_admin | 管理本部门用户、文章审核 |
| 编辑 | editor | 创建和编辑文章 |
| 审核员 | reviewer | 审核文章 |
| 访客 | visitor | 只读权限 |

### 权限对照表

| 权限 | 超级管理员 | 部门管理员 | 编辑 | 审核员 | 访客 |
|------|-----------|-----------|------|--------|------|
| 创建文章 | ✓ | ✓ | ✓ | ✗ | ✗ |
| 审核文章 | ✓ | ✓ | ✗ | ✓ | ✗ |
| 管理所有用户 | ✓ | ✗ | ✗ | ✗ | ✗ |
| 管理部门用户 | ✓ | ✓ | ✗ | ✗ | ✗ |
| 管理部门 | ✓ | ✓ | ✗ | ✗ | ✗ |
| 管理分类 | ✓ | ✗ | ✗ | ✗ | ✗ |
| 管理评论 | ✓ | ✗ | ✗ | ✗ | ✗ |

### 新用户注册

新用户通过注册页面注册时，默认角色为 **编辑 (editor)**。

## 环境配置

### 配置文件位置

配置文件位于 `cms_hub/settings.py`

### 主要配置项

```python
# 密钥（生产环境请修改）
SECRET_KEY = 'django-insecure-cms-hub-secret-key-for-development-only'

# 调试模式（生产环境请设置为 False）
DEBUG = True

# 允许的主机
ALLOWED_HOSTS = ['*']

# 数据库配置（默认使用 SQLite）
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# 语言和时区
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'

# 静态文件和媒体文件
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# 登录相关
LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'
```

### 生产环境配置建议

1. **修改 SECRET_KEY**：
```python
import os
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'your-secret-key')
```

2. **关闭 DEBUG 模式**：
```python
DEBUG = False
```

3. **配置允许的主机**：
```python
ALLOWED_HOSTS = ['your-domain.com', 'www.your-domain.com']
```

4. **使用生产数据库**（如 PostgreSQL 或 MySQL）：
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'cms_hub',
        'USER': 'your-username',
        'PASSWORD': 'your-password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 项目结构

```
GBS_cms_hub/
├── apps/
│   ├── accounts/          # 用户账户模块
│   │   ├── models.py      # 用户模型、角色定义
│   │   ├── forms.py       # 注册表单
│   │   ├── views.py       # 用户视图
│   │   └── urls.py        # URL 路由
│   ├── content/           # 内容管理模块
│   │   ├── models.py      # 文章、分类模型
│   │   ├── views.py       # 管理后台视图
│   │   ├── views_public.py # 前台视图
│   │   └── urls.py        # URL 路由
│   ├── review/            # 审核模块
│   ├── admin_panel/       # 后台管理面板
│   └── core/              # 核心模块
├── cms_hub/               # 项目配置
│   ├── settings.py        # 配置文件
│   ├── urls.py            # 主路由
│   └── wsgi.py            # WSGI 入口
├── templates/             # 模板文件
├── static/                # 静态文件
├── media/                 # 媒体文件
├── manage.py              # Django 管理脚本
├── create_default_users.py # 默认数据创建脚本
└── requirements.txt       # 依赖列表
```

## 常用命令

### 数据库相关

```bash
# 创建迁移文件
python manage.py makemigrations

# 执行迁移
python manage.py migrate

# 查看迁移状态
python manage.py showmigrations
```

### 用户管理

```bash
# 创建超级管理员
python manage.py createsuperuser

# 修改用户密码
python manage.py changepassword <username>
```

### 开发服务器

```bash
# 启动开发服务器（默认端口 8000）
python manage.py runserver

# 指定端口
python manage.py runserver 0.0.0.0:8080
```

## 修改用户角色

### 方法一：通过 Django Admin

1. 以 `admin` 账号登录
2. 访问 http://127.0.0.1:8000/admin/
3. 在 **User Profiles** 中找到对应用户
4. 修改 **角色** 字段并保存

### 方法二：通过后台管理面板

1. 以超级管理员或部门管理员登录
2. 访问用户管理页面
3. 编辑用户资料并修改角色

## 常见问题

### 1. 数据库迁移失败

确保已安装所有依赖：
```bash
pip install -r requirements.txt
```

### 2. 静态文件找不到

收集静态文件：
```bash
python manage.py collectstatic
```

### 3. 无法登录

检查用户是否已激活，或重置密码：
```bash
python manage.py changepassword <username>
```

## 开发说明

### 添加新权限

在 `apps/accounts/models.py` 的 `UserProfile` 类中添加权限判断方法：

```python
def can_do_something(self):
    return self.role in ['super_admin', 'dept_admin']
```

### 添加新角色

在 `apps/accounts/models.py` 的 `ROLE_CHOICES` 中添加：

```python
ROLE_CHOICES = [
    ('super_admin', '超级管理员'),
    ('dept_admin', '部门管理员'),
    ('editor', '编辑'),
    ('reviewer', '审核员'),
    ('visitor', '访客'),
    # 添加新角色
    ('new_role', '新角色'),
]
```

## 许可证

本项目仅供学习和内部使用。
