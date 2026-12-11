from django.urls import path
from . import views

urlpatterns = [
    path('', views.login, name='login'),
    path('home/', views.home, name='home'),
    path('poems/', views.poem_list, name='poem_list'),
    path('poems/add/', views.poem_add, name='poem_add'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
]
