from blog.models import Media, MediaAltSize
from rest_framework import viewsets, serializers, status
from .blog import BlogSerializer
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from blog.generator.image import optimize_image
from django.core.files.base import ContentFile
import requests
from blog.api.media_alt_size import MediaAltSizeSerializer


# List all media, update a media, delete a media, or create a new media filter by blog.
class MediaSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Media
        fields = ["id", "name", "file", "created_at", "updated_at", "alt_text", "blog"]


class MediaViewSet(viewsets.ModelViewSet):
    queryset = Media.objects.all()
    serializer_class = MediaSerializer

    def get_queryset(self):
        blogid = self.kwargs.get("blogid")
        media = Media.objects.filter(blog=blogid)
        return media

    # Create action for creating alt sizes
    @action(detail=True, methods=["post"], permission_classes=[AllowAny])
    def create_alt_size(self, request, pk=None, blogid=None):
        # Get token from query args
        token = request.query_params.get("token", None)
        if token != "eifeefeo9Yiefoojeikaexei8mev7eil":
            return Response(
                {"error": "Invalid token"}, status=status.HTTP_401_UNAUTHORIZED
            )

        size = request.query_params.get("size", None)

        if size is None:
            return Response(
                {"error": "Size is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        media = self.get_object()

        alt_size = MediaAltSize.objects.filter(media=media, size=size).first()
        name_without_media = media.file.name.replace("media/", "")
        name_without_media = name_without_media.replace(".webp", f"-{size}.webp")

        if alt_size is None:
            tmp_file = f"/tmp/{media.id}.webp"

            with open(tmp_file, "wb") as f:
                f.write(requests.get(media.file.url).content)

            output_file = f"/tmp/{media.id}.{size}.webp"
            width = int(size.split("x")[0])
            height = int(size.split("x")[1])
            optimize_image(tmp_file, output_file, 100, width, height)

            output_file_ptr = open(output_file, "rb")

            alt_size = MediaAltSize(
                media=media,
                file=ContentFile(
                    output_file_ptr.read(),
                    name=name_without_media,
                ),
                alt_text=media.alt_text,
                size=size,
            )

            alt_size.save()

        alt_size_serializer = MediaAltSizeSerializer(alt_size)
        return Response(
            {
                "alt_size": alt_size_serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )
