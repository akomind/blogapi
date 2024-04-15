from blog.models import Blog, Category
from rest_framework import routers, serializers, viewsets
from .blog import BlogSerializer


# List all categories, update a category, delete a category, or create a new category filter by blog.
class CategorySerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description", "blog"]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_queryset(self):
        blogid = self.kwargs.get("blogid")
        name = self.request.query_params.get("name")
        if name:
            categories = Category.objects.filter(blog=blogid, name=name)
        else:
            categories = Category.objects.filter(blog=blogid)
        return categories
