from django.urls import path
from . import views

urlpatterns = [
path('register/', views.register, name='signup'),
path('profile/', views.profile, name='profile'),
path('users/<str:username>/', views.user_profile, name='user_profile'),
path('users/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
]