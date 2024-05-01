import re
import random
import requests
from . import openai
from django.utils.text import slugify
from django.core.management.base import BaseCommand, CommandError
from blog.models import Category, Blog, Author, Post, Media

from django.core.files.base import ContentFile
from django.core.files.temp import NamedTemporaryFile
from blog.models import Media

from PIL import Image


def optimize_image(input_path, output_path, quality=80):
    # Abrir la imagen original
    with Image.open(input_path) as img:
        # Convertir la imagen a formato optimizado para reducir tamaño si es posible
        if img.mode != "RGB":
            img = img.convert("RGB")

        # Guardar la imagen optimizada con calidad especificada
        img.save(output_path, "WEBP", quality=quality, optimize=True)


def generate_image(prompt):
    print(f"Generating image for prompt: {prompt}")
    prompt = f"""
    {prompt}
    """

    prompt = prompt.strip()
    response = openai.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )

    return response.data[0].url


def parse_media_bbcode(html):
    # Find all media bbcode tags
    matches = re.findall(r"\[media\](.*?)\[/media\]", html)

    # Replace all media bbcode tags with image tags
    for media_id in matches:
        media_instance = Media.objects.get(id=media_id)
        html = html.replace(
            f"[media]{media_id}[/media]",
            f'<div class="flex justify-center items-center m-2"><img src="{media_instance.file.url}" alt="{media_instance.alt_text}" class="w-auto h-auto max-w-full max-h-full" style="max-width:400px; max-height:400px;"></div>',
        )

    return html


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

        img_tmp_final = NamedTemporaryFile(delete=True)

        optimize_image(img_temp.name, img_tmp_final.name)

        media_instance = Media(
            name=title + " - " + str(k),
            file=ContentFile(
                img_tmp_final.read(),
                name=f"{blog.domain}/{slugify(title)}-{str(k)}.webp",
            ),
            blog=blog,
            alt_text=image_description,
        )
        media_instance.save()

        k += 1
        html = html.replace(
            f"<ia-image>{image_description}</ia-image>",
            f"[media]{media_instance.id}[/media]",
        )

    return html
