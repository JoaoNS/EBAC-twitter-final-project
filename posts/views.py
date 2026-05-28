from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Post, Comment, Like
from .serializers import PostSerializer, CommentSerializer, LikeSerializer


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by('-created_at')
    serializer_class = PostSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    # Endpoint customizado: /api/posts/{id}/like/
    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        post = self.get_object()
        user = request.user

        if not user.is_authenticated:
            return Response({'error': 'Você precisa estar logado para curtir posts.'},
                            status=status.HTTP_401_UNAUTHORIZED)

        like, created = Like.objects.get_or_create(user=user, post=post)
        if not created:
            like.delete()
            return Response({'status': 'unliked'}, status=status.HTTP_200_OK)
        return Response({'status': 'liked'}, status=status.HTTP_201_CREATED)

@login_required
@require_POST
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    like, created = Like.objects.get_or_create(
        user=request.user,
        post=post
    )

    if not created:
        like.delete()

    return JsonResponse({
        'likes': post.likes.count()
    })

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by('-created_at')
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        post_id = self.request.data.get('post')
        if not post_id:
            raise PermissionDenied("Você precisa informar o ID do post.")

        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            raise PermissionDenied("Post não encontrado.")

        serializer.save(user=self.request.user, post=post)


class LikeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Like.objects.all().order_by('-created_at')
    serializer_class = LikeSerializer
    permission_classes = [IsAuthenticated]


@login_required
def home_view(request):
    if request.method == 'POST':
        # Detecta se é criação de post ou comentário
        if 'content' in request.POST and 'post' not in request.POST:
            # Criar novo post
            content = request.POST.get('content')
            if content:
                Post.objects.create(author=request.user, content=content)
                return redirect('posts:home')

        elif 'content' in request.POST and 'post' in request.POST:
            # Criar comentário
            content = request.POST.get('content')
            post_id = request.POST.get('post')
            if content and post_id:
                try:
                    post = Post.objects.get(id=post_id)
                    Comment.objects.create(user=request.user, post=post, content=content)
                except Post.DoesNotExist:
                    pass  # Ignora se o post não existir
            return redirect('posts:home')

    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'posts/home.html', {'posts': posts})
