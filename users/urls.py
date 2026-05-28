from django.urls import path
from .views import register_view, login_view, logout_view, home_view, edit_profile_view, profile_view, toggle_follow_view

app_name = 'users'

urlpatterns = [
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('home/', home_view, name='home'),
    path('profile/edit/', edit_profile_view, name='edit-profile'),
    path('<str:username>/', profile_view, name='profile'),
    path('<str:username>/follow/', toggle_follow_view, name='toggle-follow'),
]
