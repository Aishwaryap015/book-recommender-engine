from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [

    # Admin Panel
    path('admin/', admin.site.urls),

    # Main Home Page
    path('', views.index, name='index'),

    # BOOK DETAIL PAGE
    path('book/<int:id>/', views.book_detail, name='book_detail'),

    # SECTION PAGE
    path('section/<str:section_name>/',
         views.section_page,
         name='section_page'),

    # Unified Auth Paths
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('guest-login/', views.guest_login_view, name='guest_login'),
    path('logout/', views.logout_view, name='logout'),

]