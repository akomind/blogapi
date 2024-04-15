from blog.models import Post, Category
from rest_framework import routers, serializers, viewsets
from .author import AuthorSerializer
from .category import CategorySerializer
from .blog import BlogSerializer
from .media import MediaSerializer

from blog.generator.image import parse_media_bbcode
from rest_framework.pagination import PageNumberPagination

from .pagination import (
    CustomPagination,
)  # Asegúrate de importar correctamente tu clase de paginación


# List all posts, update a post, delete a post, or create a new post filter by blog.
class PostSerializer(serializers.HyperlinkedModelSerializer):
    author = AuthorSerializer()
    categories = CategorySerializer(many=True)
    blog = BlogSerializer()
    featured_image = MediaSerializer()

    # pre process body with a custom method
    def get_body(self, obj):
        return parse_media_bbcode(obj.body)

    body = serializers.SerializerMethodField("get_body")

    class Meta:
        model = Post
        fields = [
            "id",
            "title",
            "author",
            "slug",
            "body",
            "created_at",
            "updated_at",
            "description",
            "categories",
            "blog",
            "featured_image",
        ]


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    pagination_class = CustomPagination

    def get_queryset(self):
        blogid = self.kwargs.get("blogid")
        category = self.request.query_params.get("category", None)

        if category is not None:
            # Get the current category and all its subcategories
            current_category = Category.objects.get(id=category)
            # Retrieve all subcategories recursively
            subcategories = current_category.get_descendants(include_self=True)

            # Use the subcategories in the filter
            posts = Post.objects.filter(
                blog=blogid, categories__in=subcategories
            ).distinct()
        else:
            posts = Post.objects.filter(blog=blogid).distinct()

        return posts
