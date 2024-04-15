from rest_framework import routers, serializers, viewsets
from .blog import BlogViewSet
from .category import CategoryViewSet
from .post import PostViewSet
from .author import AuthorViewSet
from .media import MediaViewSet
router = routers.DefaultRouter()

router.register(r'blogs', BlogViewSet)
router.register(r'blogs/(?P<blogid>[-\d]+)/categories', CategoryViewSet)
router.register(r'blogs/(?P<blogid>[-\d]+)/media', MediaViewSet)
router.register(r'blogs/(?P<blogid>[-\d]+)/authors', AuthorViewSet, basename='author')
router.register(r'blogs/(?P<blogid>[-\d]+)/posts', PostViewSet)

