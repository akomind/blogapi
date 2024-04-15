from blog.models import Author
from rest_framework import routers, serializers, viewsets
from .blog import BlogSerializer

# List all authors, update an author, delete an author, or create a new author filter by blog.
class AuthorSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Author
        fields = ['name', 'bio']

class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

    def get_queryset(self):
        blogid = self.kwargs.get('blogid')
        authors = Author.objects.filter(blog=blogid)
        return authors
    