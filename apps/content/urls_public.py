from django.urls import path
from . import views_public

urlpatterns = [
    path('', views_public.HomeView.as_view(), name='home'),
    path('articles/', views_public.ArticleListView.as_view(), name='article_list'),
    path('articles/category/<slug:slug>/', views_public.ArticleByCategoryView.as_view(), name='article_by_category'),
    path('articles/<int:pk>/', views_public.ArticleDetailView.as_view(), name='article_detail'),
    path('articles/<int:pk>/comment/', views_public.AddCommentView.as_view(), name='add_comment'),
    path('search/', views_public.SearchView.as_view(), name='search'),
]
