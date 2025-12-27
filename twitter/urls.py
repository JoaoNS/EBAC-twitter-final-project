from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Rotas de usuários (autenticação)
    path('users/', include('users.urls')),

    # Tudo relacionado a posts (HTML + API)
    path('', include('posts.urls')),
]
