from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/', views.add_target, name='add_target'),
    path('scrape-now/', views.force_scrape, name='force_scrape'),
    
    # Nouvelles fonctionnalités de la Phase Pro
    path('signup/', views.signup_view, name='signup'),
    path('export-excel/', views.export_history_excel, name='export_excel'),
    
    path('login/', auth_views.LoginView.as_view(template_name='tracker/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]