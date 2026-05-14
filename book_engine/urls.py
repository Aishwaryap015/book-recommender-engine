from django.urls import path
from core import views # or wherever your views.py is

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'), # MUST MATCH JS FETCH
    path('api/login/', views.login_view, name='login'),
    # ... other paths
]