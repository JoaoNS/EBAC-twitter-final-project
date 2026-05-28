from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .views import toggle_like

app_name = 'posts'

# ⚙️ Registrando os endpoints da API
router = DefaultRouter()
router.register(r'posts', views.PostViewSet, basename='post')
router.register(r'comments', views.CommentViewSet, basename='comment')
router.register(r'likes', views.LikeViewSet, basename='like')

urlpatterns = [
    # Página inicial (HTML)
    path('', views.home_view, name='home'),
    path('api/posts/<int:post_id>/like/', toggle_like, name='toggle-like'),

    # Endpoints da API
    path('api/', include(router.urls)),
]
