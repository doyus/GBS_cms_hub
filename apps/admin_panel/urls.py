from django.urls import path
from . import views

urlpatterns = [
    path('', views.AdminDashboardView.as_view(), name='admin_dashboard'),
    
    path('users/', views.UserListView.as_view(), name='admin_user_list'),
    path('users/<int:pk>/edit/', views.UserEditView.as_view(), name='admin_user_edit'),
    path('users/<int:pk>/toggle/', views.UserToggleView.as_view(), name='admin_user_toggle'),
    
    path('departments/', views.DepartmentListView.as_view(), name='admin_department_list'),
    path('departments/create/', views.DepartmentCreateView.as_view(), name='admin_department_create'),
    path('departments/<int:pk>/edit/', views.DepartmentUpdateView.as_view(), name='admin_department_edit'),
    path('departments/<int:pk>/delete/', views.DepartmentDeleteView.as_view(), name='admin_department_delete'),
    
    path('categories/', views.CategoryListView.as_view(), name='admin_category_list'),
    path('categories/create/', views.CategoryCreateView.as_view(), name='admin_category_create'),
    path('categories/<int:pk>/edit/', views.CategoryUpdateView.as_view(), name='admin_category_edit'),
    path('categories/<int:pk>/delete/', views.CategoryDeleteView.as_view(), name='admin_category_delete'),
    
    path('comments/', views.CommentListView.as_view(), name='admin_comment_list'),
    path('comments/<int:pk>/approve/', views.CommentApproveView.as_view(), name='admin_comment_approve'),
    path('comments/<int:pk>/reject/', views.CommentRejectView.as_view(), name='admin_comment_reject'),
    path('comments/<int:pk>/toggle/', views.CommentToggleView.as_view(), name='admin_comment_toggle'),
]
