from blog.models import Blog
from rest_framework import routers, serializers, viewsets
from .category import CategorySerializer


# List all blogs, update a blog, delete a blog, or create a new blog.
class BlogSerializer(serializers.HyperlinkedModelSerializer):
    top_menu_categories = CategorySerializer(many=True)

    class Meta:
        model = Blog
        fields = [
            "title",
            "domain",
            "created_at",
            "updated_at",
            "description",
            "top_menu_categories",
        ]


class BlogViewSet(viewsets.ModelViewSet):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
