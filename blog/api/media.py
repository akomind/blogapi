from blog.models import Media
from rest_framework import routers, serializers, viewsets
from .blog import BlogSerializer

# List all media, update a media, delete a media, or create a new media filter by blog.
class MediaSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Media
        fields = ['name', 'file', 'created_at', 'updated_at', 'alt_text', 'blog']

class MediaViewSet(viewsets.ModelViewSet):
    queryset = Media.objects.all()
    serializer_class = MediaSerializer

    def get_queryset(self):
        blogid = self.kwargs.get('blogid')
        media = Media.objects.filter(blog=blogid)
        return media