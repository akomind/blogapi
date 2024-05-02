from blog.models import Media, MediaAltSize
from rest_framework import viewsets, serializers, status
from .blog import BlogSerializer
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from blog.generator.image import optimize_image
from django.core.files.base import ContentFile
import requests


# List all media, update a media, delete a media, or create a new media filter by blog.
class MediaAltSizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaAltSize
        fields = ["file", "alt_text", "size"]
