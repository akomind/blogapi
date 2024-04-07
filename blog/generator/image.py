import re
import random
import requests
from . import openai
from django.utils.text import slugify
from django.core.management.base import BaseCommand, CommandError
from blog.models import Category, Blog, Author, Post, Media

from django.core.files.base import ContentFile
from django.core.files.temp import NamedTemporaryFile

def generate_image(prompt):
    response = openai.images.generate(
        model="dall-e-3", prompt=prompt, size="1024x1024", quality="standard", n=1
    )

    return response.data[0].url


def parse_ia_image_bbcode(html, blog, title):

    k = 0
    # Find all ia-image bbcode tags
    matches = re.findall(r"<ia-image>(.*?)</ia-image>", html)

    # Replace all ia-image bbcode tags with image tags
    for image_description in matches:
        image_url = generate_image(image_description)
        image = requests.get(image_url)

        if image.status_code != 200:
            raise CommandError(f"Failed to download image from {image_url}")

        img_temp = NamedTemporaryFile(delete=True)
        img_temp.write(image.content)
        img_temp.flush()
        img_temp.seek(0)

        media_instance = Media(
            name=title + ' - ' + str(k),
            file=ContentFile(
                img_temp.read(),
                name=f"{blog.domain}/{slugify(title)}-{str(k)}.jpg",
            ),
            blog=blog,
            alt_text=image_description,
        )
        media_instance.save()

        k += 1
        html = html.replace(f'<ia-image>{image_description}</ia-image>', f'[media]{media_instance.id}[/media]')

    return html