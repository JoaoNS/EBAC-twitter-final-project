from django.urls import path
from .views import FollowToggleView, FollowersListView, FollowingListView

urlpatterns = [
    path('toggle/<str:username>/', FollowToggleView.as_view(), name='follow-toggle'),
    path('followers/<str:username>/', FollowersListView.as_view(), name='followers-list'),
    path('following/<str:username>/', FollowingListView.as_view(), name='following-list'),
]
