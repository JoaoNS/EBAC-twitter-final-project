from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash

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
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Nome de usuário já existe.')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        messages.success(request, 'Conta criada com sucesso!')
        return redirect('login')

    return render(request, 'users/register.html')

def home_view(request):
    return render(request, 'users/home.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Login realizado com sucesso!')
            return redirect('users:home')
        else:
            messages.error(request, 'Usuário ou senha inválidos.')

    return render(request, 'users/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'Você saiu da conta.')
    return redirect('users:login')

def profile_view(request, username):
    user_profile = get_object_or_404(User, username=username)
    return render(request, 'users/profile.html', {
        'profile_user': user_profile
    })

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