from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.user_signup_view, name='user_signup'),
    path('login/', views.user_login_view, name='user_login'),
    path('logout/', views.user_logout_view, name='user_logout'),
    path('dashboard/', views.user_dashboard_view, name='user_dashboard'),
]
