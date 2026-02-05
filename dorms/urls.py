from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs
    path('', views.landing, name='landing'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('profile/', views.user_profile, name='user_profile'),
    
    # Owner URLs
    path('owner/dashboard/', views.owner_dashboard, name='owner_dashboard'),
    path('owner/dorm/create/', views.create_dorm, name='create_dorm'),
    path('owner/dorm/<int:pk>/edit/', views.edit_dorm, name='edit_dorm'),
    path('owner/dorm/<int:pk>/delete/', views.delete_dorm, name='delete_dorm'),
    path('owner/dorm/<int:pk>/upload-image/', views.upload_dorm_image, name='upload_image'),
    path('owner/image/<int:pk>/delete/', views.delete_dorm_image, name='delete_image'),
    
    # Renter URLs
    path('dorms/', views.renter_home, name='renter_home'),
    path('dorm/<int:pk>/', views.dorm_detail, name='dorm_detail'),
    path('search/', views.search_dorms, name='search_dorms'),
]
