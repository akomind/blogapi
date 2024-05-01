import os
import json
import random
import requests
from django.core.management.base import BaseCommand, CommandError
from blog.models import Category, Blog, Author, Post, Media
from blog.generator.image import optimize_image


class Command(BaseCommand):
    help = "Optimize image sizes for a blog, reducing file size."

    def add_arguments(self, parser):
        parser.add_argument(
            "blog_id", type=int, help="ID of the blog to optimize images for."
        )

    def handle(self, *args, **options):
        blog_id = options["blog_id"]

        self.stdout.write(f"Optimizing images for blog ID {blog_id}.")

        current_media = Media.objects.filter(blog_id=blog_id)

        for media in current_media:
            # Download to tmp file
            tmp_file = f"/tmp/{media.id}.jpg"

            with open(tmp_file, "wb") as f:
                f.write(requests.get(media.file.url).content)

            print(f"Optimizing image {media.name}.")
            # Optimize image
            output_file = f"/tmp/{media.id}.optimized.webp"

            optimize_image(tmp_file, output_file)

            name_without_media = media.file.name.replace("media/", "")
            # change extension to webp
            name_without_media = name_without_media.replace(".jpg", ".webp")

            # Save optimized image
            with open(output_file, "rb") as f:
                media.file.save(name_without_media, f)

            print(f"Before: {os.path.getsize(tmp_file)} bytes")
            print(f"After: {os.path.getsize(output_file)} bytes")
            # Remove tmp files
            os.remove(tmp_file)
            os.remove(output_file)

            self.stdout.write(f"Optimized image {media.name}.")
        self.stdout.write(f"Optimized images for blog ID {blog_id}.")
