from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser

user = settings.AUTH_USER_MODEL

class User(AbstractUser):
    bio = models.TextField(blank=True)
    profile_image = models.ImageField(upload_to='profiles/', null=True, blank=True)

    def __str__(self):
        return self.username

class Follow(models.Model):
    follower = models.ForeignKey(
        user,
        on_delete=models.CASCADE,
        related_name='following'
    )
    following = models.ForeignKey(
        user,
        on_delete=models.CASCADE,
        related_name='followers'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')

    def __str__(self):
        return f"{self.follower} → {self.following}"