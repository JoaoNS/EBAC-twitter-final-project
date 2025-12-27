from rest_framework import generics, permissions
from rest_framework.response import Response
from .models import Follow
from users.models import User
from .serializers import FollowSerializer

class FollowToggleView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, username):
        try:
            target = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'detail': 'user not found'}, status=404)
        if target == request.user:
            return Response({'detail':'cannot follow yourself'}, status=400)
        obj, created = Follow.objects.get_or_create(follower=request.user, following=target)
        if created:
            return Response({'detail':'followed'})
        else:
            obj.delete()
            return Response({'detail':'unfollowed'})

class FollowersListView(generics.ListAPIView):
    serializer_class = FollowSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        username = self.kwargs.get('username')
        return Follow.objects.filter(following__username=username)

class FollowingListView(generics.ListAPIView):
    serializer_class = FollowSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        username = self.kwargs.get('username')
        return Follow.objects.filter(follower__username=username)
