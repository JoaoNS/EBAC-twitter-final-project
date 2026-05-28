from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.views.decorators.http import require_POST
from django.http import JsonResponse

from posts.models import Post
from .models import User, Follow
from users.models import Follow
from .forms import UserUpdateForm

User = get_user_model()

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']

        if password != password2:
            messages.error(request, 'As senhas não coincidem.')
            return redirect('users:register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Nome de usuário já existe.')
            return redirect('users:register')

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        messages.success(request, 'Conta criada com sucesso!')
        return redirect('users:login')

    return render(request, 'users/register.html')

def logout_view(request):
    logout(request)
    return redirect('users:login')

def home_view(request):
    tab = request.GET.get('tab', 'explore')

    if tab == 'following':
        following_ids = Follow.objects.filter(
            follower=request.user
        ).values_list('following_id', flat=True)

        posts = Post.objects.filter(
            author_id__in=following_ids
        ).order_by('-created_at')
    else:
        posts = Post.objects.all().order_by('-created_at')

    return render(request, 'posts/home.html', {
        'posts': posts,
        'tab': tab
    })

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('users:home')
        else:
            return render(request, 'users/login.html', {
                'error': 'Usuário ou senha inválidos'
            })

    return render(request, 'users/login.html')


def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)

    followers_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()

    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(
            follower=request.user,
            following=profile_user
        ).exists()

    context = {
        'profile_user': profile_user,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_following': is_following,
    }

    return render(request, 'users/profile.html', context)

@login_required
def edit_profile_view(request):
    user_form = UserUpdateForm(instance=request.user)
    password_form = PasswordChangeForm(request.user)

    if request.method == 'POST':

        if 'update_profile' in request.POST:
            user_form = UserUpdateForm(
                request.POST,
                request.FILES,
                instance=request.user
            )

            if user_form.is_valid():
                user_form.save()
                messages.success(request, 'Perfil atualizado com sucesso!')
                return redirect('users:edit-profile')

        elif 'change_password' in request.POST:
            password_form = PasswordChangeForm(request.user, request.POST)

            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Senha alterada com sucesso!')
                return redirect('users:edit-profile')

    return render(request, 'users/edit_profile.html', {
        'user_form': user_form,
        'password_form': password_form
    })

@login_required
@require_POST
def toggle_follow_view(request, username):
    user_to_follow = get_object_or_404(User, username=username)

    if user_to_follow == request.user:
        return redirect('users:profile', username=username)

    follow, created = Follow.objects.get_or_create(
        follower=request.user,
        following=user_to_follow
    )

    if not created:
        follow.delete()

    return redirect('users:profile', username=username)