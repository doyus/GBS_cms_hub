from django.urls import path
from . import views

urlpatterns = [
    path('', views.ReviewDashboardView.as_view(), name='review_dashboard'),
    path('articles/<int:pk>/', views.ReviewArticleView.as_view(), name='review_article'),
    path('logs/', views.ReviewLogListView.as_view(), name='review_logs'),
]
