from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.shift_list, name='shift_list'),
    path('export/csv/', views.export_shifts_csv, name='export_shifts_csv'),
    path('login/', auth_views.LoginView.as_view(template_name='shifts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('shifts/edit/', views.shift_edit, name='shift_edit'),
]