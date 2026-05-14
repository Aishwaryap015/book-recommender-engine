from django.urls import path
from core import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/register/', views.register_view),
    path('api/login/', views.login_view),
    path('api/guest-login/', views.guest_login_view),
    path('api/save-preferences/', views.save_preferences),
]